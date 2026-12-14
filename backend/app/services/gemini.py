"""Shared Gemini API client for screening, explanations, and resume drafts."""

from dataclasses import dataclass
import asyncio
import json
import logging
import re
import time
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


def redact_personal_data(value: Any) -> Any:
    """Redact direct contact identifiers before sending data to a cloud model."""
    if isinstance(value, str):
        value = re.sub(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", "[EMAIL]", value, flags=re.I)
        value = re.sub(r"(?:https?://)?(?:www\.)?(?:github\.com|linkedin\.com)/\S+", "[PROFILE LINK]", value, flags=re.I)
        return re.sub(r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)", "[PHONE]", value)
    if isinstance(value, list):
        return [redact_personal_data(item) for item in value]
    if isinstance(value, dict):
        return {key: redact_personal_data(item) for key, item in value.items()}
    return value


@dataclass
class ChatResult:
    content: str
    model: str


class GeminiUnavailable(RuntimeError):
    pass


class GeminiService:
    @property
    def models(self) -> list[str]:
        return list(dict.fromkeys(
            model.strip() for model in settings.GEMINI_MODELS.split(",") if model.strip()
        ))

    @property
    def configured(self) -> bool:
        return bool(settings.GEMINI_API_KEY and self.models)

    async def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int = 500,
        response_format: dict[str, Any] | None = None,
        timeout: float = 35.0,
    ) -> ChatResult:
        if not self.configured:
            raise GeminiUnavailable("Gemini is not configured. Set GEMINI_API_KEY and at least one Gemini model in backend/.env.")

        # Gemini accepts system instructions separately from conversation turns.
        redacted = redact_personal_data(messages)
        system_text = "\n\n".join(item["content"] for item in redacted if item.get("role") == "system")
        contents = [
            {"role": "model" if item.get("role") == "assistant" else "user",
             "parts": [{"text": item.get("content", "")}]} 
            for item in redacted if item.get("role") != "system"
        ]
        payload: dict[str, Any] = {
            "contents": contents,
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        }
        if system_text:
            payload["system_instruction"] = {"parts": [{"text": system_text}]}
        if response_format == {"type": "json_object"}:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        headers = {"x-goog-api-key": settings.GEMINI_API_KEY, "Content-Type": "application/json"}
        failures: list[str] = []
        total_budget = min(timeout, 20.0)
        deadline = asyncio.get_running_loop().time() + total_budget
        try:
            async with httpx.AsyncClient(timeout=total_budget) as client:
                for index, model in enumerate(self.models):
                    remaining = deadline - asyncio.get_running_loop().time()
                    if remaining <= 0:
                        failures.append("total request time budget exceeded")
                        break
                    model_budget = remaining / (len(self.models) - index)
                    request_started = time.monotonic()
                    try:
                        async with asyncio.timeout(model_budget):
                            response = await client.post(
                                f"{settings.GEMINI_BASE_URL.rstrip('/')}/models/{model}:generateContent",
                                headers=headers,
                                json=payload,
                                timeout=model_budget,
                            )
                        response.raise_for_status()
                        data = response.json()
                    except httpx.HTTPStatusError as exc:
                        status = exc.response.status_code
                        guidance = {
                            400: "request rejected; check model ID and request configuration",
                            401: "API key rejected; verify GEMINI_API_KEY",
                            403: "API key or project is not permitted to use this model",
                            404: "model or generation endpoint not found",
                            429: "Gemini API quota or rate limit reached",
                        }.get(status, "Gemini request failed")
                        failures.append(f"{model}: HTTP {status} ({guidance})")
                        logger.warning("Gemini request failed: model=%s http_status=%s elapsed_seconds=%.2f", model, status, time.monotonic() - request_started)
                        continue
                    except (httpx.HTTPError, TimeoutError, ValueError) as exc:
                        failures.append(f"{model}: {type(exc).__name__}")
                        logger.warning("Gemini request failed: model=%s error_type=%s elapsed_seconds=%.2f", model, type(exc).__name__, time.monotonic() - request_started)
                        continue

                    candidates = data.get("candidates", []) if isinstance(data, dict) else []
                    text_parts: list[str] = []
                    for candidate in candidates:
                        content = candidate.get("content", {}) if isinstance(candidate, dict) else {}
                        for part in content.get("parts", []) if isinstance(content, dict) else []:
                            # Gemini 3 may include thought parts alongside the final answer.
                            if isinstance(part, dict) and isinstance(part.get("text"), str) and not part.get("thought", False):
                                text_parts.append(part["text"])
                    content_text = "".join(text_parts).strip()
                    logger.info(
                        "Gemini response received: model=%s http_status=%s top_level_keys=%s candidate_count=%s "
                        "part_count=%s text_length=%s finish_reasons=%s elapsed_seconds=%.2f",
                        model, response.status_code,
                        sorted(data.keys()) if isinstance(data, dict) else type(data).__name__,
                        len(candidates),
                        sum(len(item.get("content", {}).get("parts", [])) for item in candidates if isinstance(item, dict)),
                        len(content_text),
                        [item.get("finishReason") for item in candidates if isinstance(item, dict)],
                        time.monotonic() - request_started,
                    )
                    if content_text:
                        if response_format == {"type": "json_object"}:
                            normalized = self._normalize_json_object(content_text)
                            if normalized is None:
                                failures.append(f"{model}: response was not a JSON object")
                                logger.warning("Gemini response was non-JSON: model=%s output_length=%s", model, len(content_text))
                                continue
                            content_text = normalized
                        return ChatResult(content=content_text, model=model)

                    prompt_feedback = data.get("promptFeedback", {}) if isinstance(data, dict) else {}
                    block_reason = prompt_feedback.get("blockReason") if isinstance(prompt_feedback, dict) else None
                    finish_reasons = [
                        candidate.get("finishReason") for candidate in candidates
                        if isinstance(candidate, dict) and candidate.get("finishReason")
                    ]
                    logger.warning(
                        "Gemini response had no final text: model=%s top_level_keys=%s candidates=%s block_reason=%s finish_reasons=%s",
                        model, sorted(data.keys()) if isinstance(data, dict) else type(data).__name__,
                        len(candidates), block_reason, finish_reasons,
                    )
                    failures.append(f"{model}: no final text" + (f" (blocked: {block_reason})" if block_reason else ""))

        except httpx.HTTPError as exc:
            raise GeminiUnavailable(f"Gemini request failed ({type(exc).__name__}).") from exc

        raise GeminiUnavailable("All configured Gemini models failed: " + "; ".join(failures[:3]))

    @staticmethod
    def _normalize_json_object(content: str) -> str | None:
        """Extract a JSON object from model output and return canonical JSON."""
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip(), flags=re.I)
        decoder = json.JSONDecoder()
        for start, character in enumerate(cleaned):
            if character != "{":
                continue
            try:
                parsed, _ = decoder.raw_decode(cleaned[start:])
            except ValueError:
                continue
            if isinstance(parsed, dict):
                return json.dumps(parsed, ensure_ascii=False)
        return None

    async def status(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "provider": "Gemini API", "configured": self.configured, "ready": False,
            "models": self.models, "models_available": [], "detail": None,
        }
        if not self.configured:
            result["detail"] = "Add GEMINI_API_KEY and configure one or more Gemini models in backend/.env."
            return result
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{settings.GEMINI_BASE_URL.rstrip('/')}/models",
                    headers={"x-goog-api-key": settings.GEMINI_API_KEY},
                )
                response.raise_for_status()
                items = response.json().get("models", [])
            available = {
                str(item.get("name", "")).removeprefix("models/")
                for item in items if isinstance(item, dict)
                and "generateContent" in item.get("supportedGenerationMethods", [])
            }
            result["models_available"] = [model for model in self.models if model in available]
            result["ready"] = bool(result["models_available"])
            if not result["ready"]:
                result["detail"] = "The configured model IDs were not listed as supporting generateContent for this API key."
        except httpx.HTTPStatusError as exc:
            result["detail"] = f"Gemini model check returned HTTP {exc.response.status_code}."
        except (httpx.HTTPError, ValueError, AttributeError) as exc:
            result["detail"] = f"Gemini model check failed ({type(exc).__name__})."
        return result


gemini_service = GeminiService()
