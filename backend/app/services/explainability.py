import os
import json
import httpx
from typing import Optional, Dict, Any

from app.models.schemas import (
    CandidateProfile,
    JobProfile,
    MatchResult,
    SkillTier
)
from app.core.config import settings

class ExplainabilityService:
    def __init__(self):
        self.ollama_url = settings.OLLAMA_BASE_URL
        self.ollama_model = settings.OLLAMA_MODEL
        self.groq_api_key = settings.GROQ_API_KEY
        self.groq_model = settings.GROQ_MODEL

    async def generate_grounded_explanation(
        self,
        candidate: CandidateProfile,
        job: JobProfile,
        match: MatchResult
    ) -> str:
        """
        Generates an evidence-grounded explanation for why the candidate received their score/readiness.
        Grounded ONLY in structured data (candidate's proven/practiced/foundational skills + evidence strings and JD gaps).
        """
        # Try LLM generation first
        llm_text = await self._call_llm_if_available(candidate, job, match)
        if llm_text:
            return llm_text

        # High-fidelity deterministic grounded explanation
        return self._generate_deterministic_explanation(candidate, job, match)

    async def _call_llm_if_available(
        self,
        candidate: CandidateProfile,
        job: JobProfile,
        match: MatchResult
    ) -> Optional[str]:
        prompt = (
            f"You are an objective AI career analyst. Provide a concise, 3-4 sentence evidence-grounded evaluation "
            f"for why candidate '{candidate.name}' has readiness label '{match.readiness.value}' (Score: {match.match_score}/100) for '{job.title}' at '{job.company}'.\n\n"
            f"STRICT GROUNDING RULES:\n"
            f"1. Mention ONLY skills and evidence provided below. Do not fabricate or assume unlisted experience.\n"
            f"2. Reference candidate's Proven skills: {', '.join([f'{m.skill} ({m.evidence_str})' for m in match.matched_skills if m.tier == SkillTier.PROVEN]) or 'None'}\n"
            f"3. Reference Practiced skills: {', '.join([f'{m.skill} ({m.evidence_str})' for m in match.matched_skills if m.tier == SkillTier.PRACTICED]) or 'None'}\n"
            f"4. Highlight Transferable/Partial skills: {', '.join([f'{m.skill} (bridges to {m.related_to})' for m in match.partial_skills]) or 'None'}\n"
            f"5. Explicitly state the missing skill gaps: {', '.join(match.missing_skills) or 'No major gaps'}\n"
            f"6. End with a constructive next step.\n"
        )

        # 1. Try Groq if key is present
        if self.groq_api_key:
            try:
                headers = {
                    "Authorization": f"Bearer {self.groq_api_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": self.groq_model,
                    "messages": [
                        {"role": "system", "content": "You are a precise, grounded AI career auditor."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.2,
                    "max_tokens": 300
                }
                async with httpx.AsyncClient(timeout=4.0) as client:
                    resp = await client.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        return data["choices"][0]["message"]["content"].strip()
            except Exception as e:
                print(f"[Explainability] Groq call skipped: {e}")

        # 2. Try Ollama local
        try:
            payload = {
                "model": self.ollama_model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "num_predict": 250}
            }
            async with httpx.AsyncClient(timeout=3.0) as client:
                resp = await client.post(f"{self.ollama_url}/api/generate", json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    res = data.get("response", "").strip()
                    if res:
                        return res
        except Exception:
            pass

        return None

    def _generate_deterministic_explanation(
        self,
        candidate: CandidateProfile,
        job: JobProfile,
        match: MatchResult
    ) -> str:
        proven = [m for m in match.matched_skills if m.tier == SkillTier.PROVEN]
        practiced = [m for m in match.matched_skills if m.tier == SkillTier.PRACTICED]
        foundational = [m for m in match.matched_skills if m.tier == SkillTier.FOUNDATIONAL]
        partial = match.partial_skills
        gaps = match.missing_skills

        sentences = []

        # Sentence 1: Overall qualification verdict
        if match.readiness == "Ready":
            sentences.append(
                f"Candidate demonstrates strong alignment with {job.title}, backed by {len(proven)} Proven and {len(practiced)} Practiced core competencies."
            )
        elif match.readiness == "Developing":
            sentences.append(
                f"Candidate shows solid foundational potential for {job.title}, possessing {len(proven) + len(practiced)} direct skill matches alongside key growth areas."
            )
        else:
            sentences.append(
                f"Significant skill delta identified for {job.title}: candidate matches {len(match.matched_skills)} of {len(job.required_skills)} required requirements."
            )

        # Sentence 2: Strengths grounded in evidence
        if proven:
            top_p = proven[0]
            sentences.append(
                f"Core strength: {top_p.skill} ({top_p.evidence_str})"
                + (f" and {proven[1].skill}." if len(proven) > 1 else ".")
            )
        elif practiced:
            top_pr = practiced[0]
            sentences.append(f"Demonstrated capability in {top_pr.skill} ({top_pr.evidence_str}).")

        # Sentence 3: Transferable bridges
        if partial:
            p_bridge = partial[0]
            sentences.append(
                f"Candidate's background in {p_bridge.skill} provides high transferability toward the required {p_bridge.related_to} capability."
            )

        # Sentence 4: Key gaps and action items
        if gaps:
            gap_str = ", ".join(gaps[:3])
            sentences.append(f"Targeted upskilling needed in: {gap_str} to reach full readiness.")
        else:
            sentences.append("All primary technical prerequisites are satisfied with no critical gaps detected.")

        return " ".join(sentences)

explainability_service = ExplainabilityService()
