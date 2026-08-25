import re
import numpy as np
from typing import List, Dict, Tuple, Optional, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models.schemas import (
    CandidateProfile,
    JobProfile,
    MatchResult,
    MatchedSkillDetail,
    SkillTier,
    ReadinessLabel,
    RankingWeights
)
from app.core.esco_graph import esco_graph

class MatchingEngine:
    def __init__(self):
        self.esco = esco_graph
        self._encoder = None

    @property
    def encoder(self):
        if self._encoder is None:
            try:
                import os
                # Disable noisy huggingface warnings
                os.environ["TOKENIZERS_PARALLELISM"] = "false"
                from sentence_transformers import SentenceTransformer
                self._encoder = SentenceTransformer("all-MiniLM-L6-v2")
            except Exception as e:
                self._encoder = False
        return self._encoder if self._encoder is not False else None

    def compute_semantic_similarity(self, text_a: str, text_b: str) -> float:
        """Computes dense embedding cosine similarity or TF-IDF cosine similarity."""
        if not text_a or not text_b:
            return 0.5

        if self.encoder:
            try:
                embeddings = self.encoder.encode([text_a[:1000], text_b[:1000]])
                sim = float(np.dot(embeddings[0], embeddings[1]) / (np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1]) + 1e-9))
                return max(0.0, min(1.0, sim))
            except Exception:
                pass

        # TF-IDF fallback
        try:
            vec = TfidfVectorizer(stop_words="english", max_features=500)
            matrix = vec.fit_transform([text_a[:1000], text_b[:1000]])
            sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
            return max(0.0, min(1.0, sim))
        except Exception:
            return 0.5

    def _infer_sparse_job_skills(self, title: str) -> List[str]:
        """Infers likely required skills for sparse JDs based on tech role hierarchy."""
        t_low = title.lower()
        if any(w in t_low for w in ["ceo", "chief executive", "president", "general manager"]):
            return ["Strategic Planning", "Team Leadership", "Stakeholder Management", "P&L Management", "Communication"]
        if any(w in t_low for w in ["cto", "chief technology", "vp of engineering", "vp engineering", "head of engineering"]):
            return ["System Architecture", "Strategic Planning", "Team Leadership", "Stakeholder Management", "Cloud Infrastructure"]
        if any(w in t_low for w in ["director", "engineering manager", "manager", "lead"]):
            return ["Team Leadership", "Strategic Planning", "Stakeholder Management", "Agile Methodologies", "System Architecture"]
        if any(w in t_low for w in ["product manager", "product owner", "pm "]):
            return ["Product Strategy", "Stakeholder Management", "Agile Methodologies", "Cross-Functional Collaboration"]
        if any(w in t_low for w in ["data engineer", "data platform", "etl"]):
            return ["Python", "SQL", "PostgreSQL", "Database Design", "System Architecture"]
        if any(w in t_low for w in ["data scientist", "machine learning", "ml "]):
            return ["Python", "Machine Learning", "Data Science", "Pandas", "SQL"]
        if any(w in t_low for w in ["frontend", "ui", "react", "web"]):
            return ["React", "TypeScript", "HTML/CSS", "Next.js", "Automated Testing"]
        return ["System Architecture", "REST API", "Automated Testing", "CI/CD", "Git"]

    def compute_role_alignment(self, candidate_target: str, job_title: str) -> float:
        """Computes role title hierarchy alignment between candidate target and job title."""
        if not candidate_target or not job_title:
            return 0.5
        c_tokens = set(re.findall(r"\w+", candidate_target.lower()))
        j_tokens = set(re.findall(r"\w+", job_title.lower()))
        if not c_tokens:
            return 0.5
        overlap = len(c_tokens.intersection(j_tokens))
        return overlap / max(1, len(c_tokens))

    def match_candidate_to_job(
        self,
        candidate: CandidateProfile,
        job: JobProfile,
        weights: Optional[RankingWeights] = None
    ) -> MatchResult:
        """
        Calculates tier-weighted skill match, readiness label, and multi-objective score breakdown.
        For sparse JDs (<3 explicit skills), infers standard skills from comparable postings
        and labels them clearly in the gap explanation.
        """
        weights = weights or RankingWeights()
        
        # Build candidate skill map
        candidate_skill_map: Dict[str, Any] = {}
        for s in candidate.skills:
            norm = s.normalized_name.lower()
            candidate_skill_map[norm] = s
            candidate_skill_map[s.name.lower()] = s

        matched_skills: List[MatchedSkillDetail] = []
        partial_skills: List[MatchedSkillDetail] = []
        missing_skills: List[str] = []
        
        # Check if job is sparse (< 3 explicit required skills)
        explicit_skills = list(job.required_skills or [])
        inferred_skills_added: List[str] = []
        if len(explicit_skills) < 3:
            inferred = self._infer_sparse_job_skills(job.title)
            for inf in inferred:
                if inf not in explicit_skills:
                    inferred_skills_added.append(inf)
            effective_skills = explicit_skills + inferred_skills_added
        else:
            effective_skills = explicit_skills

        total_required = len(effective_skills) if effective_skills else 1
        skill_score_sum = 0.0

        for req in effective_skills:
            req_norm = (self.esco.normalize_skill(req) or req).lower()
            is_inferred = req in inferred_skills_added
            
            # 1. Direct Match
            if req_norm in candidate_skill_map:
                cand_skill = candidate_skill_map[req_norm]
                tier_weight = {
                    SkillTier.PROVEN: 1.0,
                    SkillTier.PRACTICED: 0.8,
                    SkillTier.FOUNDATIONAL: 0.4
                }.get(cand_skill.tier, 0.5)

                matched_skills.append(MatchedSkillDetail(
                    skill=cand_skill.name + (" (inferred requirement)" if is_inferred else ""),
                    tier=cand_skill.tier,
                    evidence_str=cand_skill.evidence_str + (" [Inferred from role track]" if is_inferred else ""),
                    weight=tier_weight,
                    is_partial=False
                ))
                skill_score_sum += tier_weight
                continue

            # 2. Graph-based Partial / Related Match via ESCO
            found_partial = False
            related_skills = self.esco.get_related_skills(req)
            for rel in related_skills:
                rel_norm = rel.lower()
                if rel_norm in candidate_skill_map:
                    cand_skill = candidate_skill_map[rel_norm]
                    graph_sim = self.esco.calculate_skill_similarity(rel, req)
                    tier_multiplier = {
                        SkillTier.PROVEN: 1.0,
                        SkillTier.PRACTICED: 0.8,
                        SkillTier.FOUNDATIONAL: 0.4
                    }.get(cand_skill.tier, 0.5)

                    partial_weight = round(graph_sim * tier_multiplier, 2)
                    partial_skills.append(MatchedSkillDetail(
                        skill=cand_skill.name,
                        tier=cand_skill.tier,
                        evidence_str=f"{cand_skill.evidence_str} (Transferable to {req})",
                        weight=partial_weight,
                        is_partial=True,
                        related_to=req + (" (inferred)" if is_inferred else "")
                    ))
                    skill_score_sum += partial_weight
                    found_partial = True
                    break

            if not found_partial:
                missing_skills.append(req + (" (inferred, not explicit in posting)" if is_inferred else ""))

        # Base skill match percentage (0 to 100)
        raw_skill_ratio = min(1.0, skill_score_sum / max(1, total_required))
        skill_fit_score = raw_skill_ratio * 100.0

        # Semantic description alignment
        candidate_text = f"{candidate.experience_summary} {candidate.raw_resume_text[:1000]}"
        semantic_sim = self.compute_semantic_similarity(candidate_text, job.description)
        semantic_score = semantic_sim * 100.0

        # Blended Skill Score
        blended_skill_fit = (skill_fit_score * 0.75) + (semantic_score * 0.25)

        # Location Fit Score
        loc_pref = (candidate.location_preference or "Remote").lower()
        if job.is_remote or "remote" in job.location.lower() or "remote" in loc_pref:
            location_fit = 95.0
        elif any(part in job.location.lower() for part in loc_pref.split()):
            location_fit = 90.0
        else:
            location_fit = 60.0

        # Market Trend Score
        hot_keywords = {"Machine Learning", "PyTorch", "Kubernetes", "AWS", "FastAPI", "Next.js", "TypeScript", "Python", "Docker", "Strategic Planning", "Team Leadership"}
        job_hot_count = sum(1 for s in effective_skills if any(h.lower() in s.lower() for h in hot_keywords))
        market_trend_score = min(100.0, 70.0 + (job_hot_count * 7.5))

        # Growth Potential Score
        growth_potential_score = 85.0 if 0.5 <= raw_skill_ratio <= 0.85 else (70.0 if raw_skill_ratio > 0.85 else 60.0)

        # Role alignment factor
        target_role = candidate.target_role or candidate.target_role_suggested or "Software Engineer"
        role_alignment = self.compute_role_alignment(target_role, job.title)

        # Multi-Objective Weighted Final Score with Role-first weighting
        raw_weighted = (
            (blended_skill_fit * weights.skill_fit) +
            (location_fit * weights.location_fit) +
            (market_trend_score * weights.market_trend) +
            (growth_potential_score * weights.growth_potential)
        )
        
        # Boost for strong role alignment
        final_score = raw_weighted * (0.80 + 0.20 * role_alignment)
        final_score = round(max(10.0, min(99.0, final_score)), 1)

        # Readiness Label
        proven_practiced_ratio = (
            sum(1.0 for m in matched_skills if m.tier in (SkillTier.PROVEN, SkillTier.PRACTICED))
        ) / max(1, total_required)

        if raw_skill_ratio >= 0.80 and proven_practiced_ratio >= 0.60:
            readiness = ReadinessLabel.READY
        elif raw_skill_ratio >= 0.50:
            readiness = ReadinessLabel.DEVELOPING
        else:
            readiness = ReadinessLabel.SKILL_GAP

        score_breakdown = {
            "skill_fit": round(blended_skill_fit, 1),
            "location_fit": round(location_fit, 1),
            "market_trend": round(market_trend_score, 1),
            "growth_potential": round(growth_potential_score, 1)
        }

        # Build initial grounded structured summary
        inferred_note = f" (Includes {len(inferred_skills_added)} skills inferred from comparable role postings: {', '.join(inferred_skills_added[:3])})" if inferred_skills_added else ""
        explanation = (
            f"Candidate matches {len(matched_skills)} required skills ({len([m for m in matched_skills if m.tier == SkillTier.PROVEN])} Proven, "
            f"{len([m for m in matched_skills if m.tier == SkillTier.PRACTICED])} Practiced), "
            f"with {len(partial_skills)} transferable skill{'s' if len(partial_skills) != 1 else ''} and "
            f"{len(missing_skills)} gap{'s' if len(missing_skills) != 1 else ''} ({', '.join(missing_skills[:3]) if missing_skills else 'none'})."
            f"{inferred_note}"
        )

        return MatchResult(
            job_id=job.id,
            job=job,
            match_score=final_score,
            readiness=readiness,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            partial_skills=partial_skills,
            explanation=explanation,
            score_breakdown=score_breakdown
        )

    def rank_jobs_for_candidate(
        self,
        candidate: CandidateProfile,
        jobs: List[JobProfile],
        weights: Optional[RankingWeights] = None
    ) -> List[MatchResult]:
        target_role = candidate.target_role or candidate.target_role_suggested or "Software Engineer"
        results = [self.match_candidate_to_job(candidate, job, weights) for job in jobs]
        
        # Primary sort: Role Title Alignment; Secondary sort: Multi-objective Match Score
        results.sort(
            key=lambda r: (
                round(self.compute_role_alignment(target_role, r.job.title), 1),
                r.match_score
            ),
            reverse=True
        )
        return results


matching_engine = MatchingEngine()
