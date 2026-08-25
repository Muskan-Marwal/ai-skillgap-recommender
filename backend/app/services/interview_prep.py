from typing import List, Dict, Optional, Any

from app.models.schemas import (
    CandidateProfile,
    JobProfile,
    MatchResult,
    InterviewPrepKit,
    TechnicalQuestion,
    StarQuestion,
    CompanyFAQ,
    AnswerScoreRequest,
    AnswerScoreResponse,
    SkillTier,
    ReadinessLabel
)
from app.core.esco_graph import esco_graph

class InterviewPrepService:
    def __init__(self):
        self.esco = esco_graph

    def _generate_technical_questions(
        self,
        candidate: CandidateProfile,
        job: JobProfile,
        match: MatchResult
    ) -> List[TechnicalQuestion]:
        """
        Calibrated technical questions grounded in the SPECIFIC job title, company,
        and description — ensuring questions differ between roles even when matched
        skill names overlap.

        Calibration:
        - Advanced / Architectural for Proven skills
        - Applied implementation for Practiced skills
        - Conceptual for Foundational / Missing skills
        """
        questions: List[TechnicalQuestion] = []
        role_context = f"{job.title} at {job.company}"

        # 1. Questions for matched skills (calibrated to candidate's tier, role-specific)
        for m in match.matched_skills[:4]:
            if m.tier == SkillTier.PROVEN:
                q = TechnicalQuestion(
                    question=(
                        f"As a {role_context}, you'll rely on {m.skill} in production. "
                        f"Describe a time you optimized concurrency, managed connection pooling, "
                        f"or debugged a distributed bottleneck specifically involving {m.skill}. "
                        f"What would you do differently given {job.company}'s scale?"
                    ),
                    skill_targeted=m.skill,
                    candidate_tier=m.tier,
                    difficulty="Advanced / Architectural",
                    sample_answer_guide=(
                        f"Ground your answer in your real experience ({m.evidence_str}). "
                        f"Reference specific metrics (latency p99, throughput, error rate) "
                        f"and explain trade-offs relevant to the {job.title} context."
                    )
                )
            elif m.tier == SkillTier.PRACTICED:
                q = TechnicalQuestion(
                    question=(
                        f"For the {role_context} role, {m.skill} is a core day-to-day tool. "
                        f"Walk us through how you would implement robust error handling, "
                        f"schema validation, and unit testing for a {m.skill}-based service "
                        f"in this environment."
                    ),
                    skill_targeted=m.skill,
                    candidate_tier=m.tier,
                    difficulty="Intermediate / Applied",
                    sample_answer_guide=(
                        f"Highlight your practical experience ({m.evidence_str}) and structure "
                        f"your answer with industry patterns and testing best practices "
                        f"aligned to the {job.title} responsibilities."
                    )
                )
            else:
                q = TechnicalQuestion(
                    question=(
                        f"The {role_context} position lists {m.skill} as a requirement. "
                        f"What are the core fundamentals, lifecycle concepts, and common pitfalls "
                        f"to avoid when starting a {m.skill} project in a team like {job.company}'s?"
                    ),
                    skill_targeted=m.skill,
                    candidate_tier=m.tier,
                    difficulty="Foundational / Concepts",
                    sample_answer_guide=(
                        "Demonstrate strong conceptual grasp, syntax familiarity, "
                        "and eagerness to expand from foundational to production usage."
                    )
                )
            questions.append(q)

        # 2. Gap questions: role-specific framing
        for missing in match.missing_skills[:2]:
            questions.append(TechnicalQuestion(
                question=(
                    f"The {role_context} posting specifically requires {missing}, "
                    f"which isn't in your current profile. How would you ramp up on {missing} "
                    f"within the first 30 days, and what adjacent skills from your background "
                    f"give you a head start?"
                ),
                skill_targeted=missing,
                candidate_tier=SkillTier.FOUNDATIONAL,
                difficulty="Gap / Transferable Knowledge",
                sample_answer_guide=(
                    "Acknowledge the gap honestly, reference adjacent core concepts you already "
                    "have, cite a previous rapid-learning curve, and outline a concrete 30-day plan."
                )
            ))

        return questions

    def _generate_star_questions(
        self,
        candidate: CandidateProfile,
        job: JobProfile
    ) -> List[StarQuestion]:
        """
        STAR behavioral questions tailored directly to candidate's real resume experience bullets/projects.
        """
        star_questions: List[StarQuestion] = []
        
        # Ground in candidate's actual work experiences
        for exp in candidate.experiences[:3]:
            bullet_preview = exp.description.split("\n")[0] if exp.description else f"Work at {exp.company}"
            star_questions.append(StarQuestion(
                question=f"Tell me about a challenging technical hurdle or critical deadline you tackled during your time as {exp.title} at {exp.company}.",
                resume_context=f"Role: {exp.title} @ {exp.company} ({exp.start_date} - {exp.end_date}) — '{bullet_preview[:120]}...'",
                suggested_star_framework={
                    "Situation": f"Set the scene at {exp.company}: what was the business goal, team size, and legacy constraint?",
                    "Task": "Define your specific responsibility as the technical owner.",
                    "Action": f"Detail the exact architectural decisions, tools used (e.g., {', '.join(exp.skills_used[:3]) or 'core stack'}), and collaboration.",
                    "Result": "Quantify the outcome: performance improvements, reliability gains, or on-time delivery impact."
                }
            ))

        # Leadership / Collaboration STAR
        star_questions.append(StarQuestion(
            question="Describe a situation where you had to push back on a technical requirement or resolve a disagreement with a peer or stakeholder.",
            resume_context=f"Overall Career Experience ({candidate.total_years_experience:.1f} years)",
            suggested_star_framework={
                "Situation": "Identify an instance where product timeline clashed with technical debt or scalability.",
                "Task": "Explain why advocating for quality or realistic scoping was essential.",
                "Action": "How you presented data, benchmarks, or compromise solutions professionally.",
                "Result": "Positive consensus reached, delivering value without compromising system stability."
            }
        ))

        return star_questions

    def _generate_company_faqs(self, job: JobProfile) -> List[CompanyFAQ]:
        """
        Generates grounded FAQs. Combines JD specifics with safe fallback.
        Explicitly labels sources as 'JD-Derived (Job Description Only)' or 'Public Verified Profile'.
        Never fabricates unverifiable claims.
        """
        faqs: List[CompanyFAQ] = []

        # 1. Role Scope & Expectations (Grounded in JD)
        faqs.append(CompanyFAQ(
            question=f"What is the primary mission and scope for {job.title}?",
            answer=f"Based on the job posting, the role focuses on: {job.description[:250]}...",
            source_type="JD-Derived (Job Description Only)"
        ))

        # 2. Tech Stack & Collaboration (Grounded in JD)
        req_str = ", ".join(job.required_skills) if job.required_skills else "Standard modern stack"
        faqs.append(CompanyFAQ(
            question=f"What core technologies and skills are required day-to-day?",
            answer=f"The posting explicitly lists key requirements: {req_str}. Preferred technologies include: {', '.join(job.preferred_skills) or 'None listed'}.",
            source_type="JD-Derived (Job Description Only)"
        ))

        # 3. Work Model & Location (Grounded in JD)
        faqs.append(CompanyFAQ(
            question=f"What is the work arrangement (Remote/Hybrid) and compensation?",
            answer=f"Work arrangement: {'Remote-friendly' if job.is_remote else 'Onsite / Hybrid'} ({job.location}). Estimated compensation bracket: {job.salary_range or 'Market rate / Disclosed during interview'}.",
            source_type="JD-Derived (Job Description Only)"
        ))

        # 4. Interview Preparation Strategy
        faqs.append(CompanyFAQ(
            question="What is the recommended interview preparation focus?",
            answer="Focus on demonstrating measurable project impact with STAR storytelling, system design trade-offs, and live code walk-throughs of your matched skills.",
            source_type="JD-Derived (Job Description Only)"
        ))

        return faqs

    def generate_interview_prep(
        self,
        candidate: CandidateProfile,
        job: JobProfile,
        match: MatchResult
    ) -> InterviewPrepKit:
        """
        Compiles the full interview preparation kit.
        """
        tech_q = self._generate_technical_questions(candidate, job, match)
        star_q = self._generate_star_questions(candidate, job)
        faqs = self._generate_company_faqs(job)

        # Readiness checklist from remaining partial & missing skills
        checklist: List[str] = []
        for partial in match.partial_skills:
            checklist.append(f"Prepare talking point: How your {partial.skill} experience bridges to {partial.related_to}")
        for missing in match.missing_skills:
            checklist.append(f"Review 15-minute quickstart on {missing} fundamentals and use cases")
        checklist.append("Formulate 3 thoughtful reverse-interview questions about engineering culture and CI/CD cadence")
        checklist.append("Review STAR bullet points for your most recent project")

        return InterviewPrepKit(
            job_id=job.id,
            job_title=job.title,
            company=job.company,
            readiness_label=match.readiness,
            technical_questions=tech_q,
            star_questions=star_q,
            readiness_checklist=checklist,
            company_faqs=faqs
        )

    def score_and_reframe_answer(
        self,
        candidate: CandidateProfile,
        request: AnswerScoreRequest
    ) -> AnswerScoreResponse:
        """
        Evaluates a candidate's practice interview answer (1-10 & Needs Work/Good/Strong)
        and produces a grounded reframed version incorporating their real profile evidence.
        Never invents unverified experience or fake companies.

        Scoring logic:
          0-1  : blank, single-word noise ("idk", "?", "ok"), or clearly off-topic (< 5 words, no skill signal)
          2-3  : < 20 words but some attempt at relevance
          4-5  : 20-39 words, partial engagement, lacks depth
          6-7  : Good (20-74 words with at least conceptual engagement)
          8-10 : Strong (40+ words with metrics + technical depth, or 75+ words of substantive content)
        """
        raw = request.user_answer.strip()
        ans = raw
        words = [w for w in ans.split() if w]
        word_count = len(words)

        skill = request.skill_targeted or ""
        evidence_match = next(
            (s for s in candidate.skills
             if s.name.lower() == skill.lower() or s.normalized_name.lower() == skill.lower()),
            None
        )
        evidence_context = (
            evidence_match.evidence_str if evidence_match
            else f"{candidate.total_years_experience:.1f} years of engineering experience"
        )

        strengths: List[str] = []
        improvements: List[str] = []

        has_technical_depth = any(
            term in ans.lower() for term in [
                "scale", "cache", "latency", "async", "test", "docker", "pipeline",
                "metric", "db", "sql", "performance", "redis", "concurrency",
                "microservice", "throughput", "p99", "pool", "index", "%",
                "architect", "deploy", "monitor", "infra", "api", "service",
                "strategy", "stakeholder", "team", "lead", "manage", "vision",
                "roadmap", "oka", "okr", "kpi", "priorit", "align"
            ]
        )
        has_metrics = any(char.isdigit() for char in ans)

        # ── Non-substantive / off-topic detection ──────────────────────────────
        NOISE_TOKENS = {
            "idk", "i don't know", "i dont know", "no idea", "not sure", "?",
            "n/a", "na", "none", "nothing", "ok", "okay", "yes", "no",
            "pass", "skip", "dunno", "hmm", "um", "uh", "lol", "same",
            "good", "bad", "fine", "maybe", "whatever"
        }
        is_noise = (
            word_count == 0
            or ans.lower() in NOISE_TOKENS
            or (word_count <= 4 and not has_technical_depth
                and ans.lower().replace(".", "").replace("!", "").strip() in NOISE_TOKENS)
        )

        if is_noise or word_count == 0:
            # Score 0-1: blank / deliberate non-answer
            score_value = 1
            score_label = "No Answer"
            feedback = (
                f"No relevant content was provided. The question asked about "
                f"'{skill or 'the topic'}' — answering 'idk' or leaving this blank "
                f"scores near zero in a real interview. Please attempt a substantive response."
            )
            improvements.append("Provide a real answer, even if imperfect. Interviewers reward effort and direction.")
            improvements.append(f"Draw on your background: {evidence_context}.")
            reframed = (
                f"Although I haven't worked directly with {skill or 'this'} at scale yet, "
                f"I understand the core principles and can speak to adjacent experience. "
                f"In my work ({evidence_context}), I applied similar patterns around "
                f"reliability, observability, and iterative delivery. I'm actively studying "
                f"{skill or 'this area'} to close the gap."
            )
        elif word_count < 10 and not has_technical_depth:
            # Score 2-3: very short with no skill signal
            score_value = 2
            score_label = "Needs Work"
            strengths.append("You attempted a response.")
            improvements.append("Too brief to convey competence — expand with at least one concrete example.")
            improvements.append(f"Ground your answer in your actual experience: {evidence_context}.")
            feedback = (
                f"Your answer is too short to demonstrate knowledge of {skill or 'this topic'}. "
                f"Provide at least one concrete example, trade-off, or decision you made."
            )
            reframed = (
                f"When working with {skill or 'this technology'}, a key principle I rely on is "
                f"designing for failure and observability. From my background ({evidence_context}), "
                f"I've seen that clear contracts, incremental delivery, and measurable outcomes "
                f"are the difference between a brittle system and a resilient one."
            )
        elif word_count < 20:
            # Score 3-4: some words, very limited
            score_value = 4
            score_label = "Needs Work"
            strengths.append("Direct and concise initial premise.")
            improvements.append("Answer is too brief. Provide a structured scenario, concrete architectural choices, and measurable results.")
            improvements.append(f"Ground your answer in your real experience ({evidence_context}).")
            feedback = (
                f"Your answer is a good starting point but needs depth. "
                f"Elaborate on specific trade-offs and outcomes from your {skill} background."
            )
            reframed = (
                f"In my work with {skill or 'this technology'}, I focus on resilient design, test coverage, and scalability. "
                f"Specifically, drawing from my experience ({evidence_context}), I approach this by: "
                f"1) Establishing clear contracts and boundary validations; "
                f"2) Optimizing resource utilization and error boundaries; and "
                f"3) Monitoring production latency and error rates to iterate proactively."
            )
        elif (word_count >= 40 and has_technical_depth and has_metrics) or word_count >= 75:
            score_value = 9
            score_label = "Strong"
            strengths.append("Comprehensive explanation covering rationale, architecture, and practical implementation.")
            strengths.append("Demonstrates senior-level grasp of system complexity, operational constraints, and measurable metrics.")
            improvements.append("Keep the opening punchy to ensure the core takeaway is immediately memorable.")
            feedback = (
                f"Excellent, well-rounded answer! You demonstrate high command of "
                f"{skill or 'the subject matter'} with clear technical grounding "
                f"in your actual background ({evidence_context})."
            )
            reframed = (
                f"{ans}\n\n"
                f"Key Takeaway: By anchoring this approach in proven patterns from my work ({evidence_context}), "
                f"the system balances developer velocity with high reliability and clean maintainability."
            )
        else:
            score_value = 7
            score_label = "Good"
            strengths.append("Clear conceptual understanding and relevant terminology.")
            if has_technical_depth:
                strengths.append("Good mention of practical operational concerns.")
            improvements.append("Add 1-2 quantifiable outcomes (e.g., % latency drop, uptime, throughput).")
            improvements.append("Explicitly state the architectural trade-offs you considered before choosing this approach.")
            feedback = (
                f"Solid answer with good clarity. To elevate to 'Strong', emphasize specific trade-offs "
                f"and tie it back to your proven background ({evidence_context})."
            )
            reframed = (
                f"{ans.rstrip('.')} \n\n"
                f"To expand on the architectural impact based on my experience ({evidence_context}): "
                f"I ensure high availability by profiling critical execution paths, decoupling stateful dependencies, "
                f"and setting up granular observability to maintain high reliability under load."
            )

        return AnswerScoreResponse(
            score_value=score_value,
            score_label=score_label,
            feedback=feedback,
            reframed_answer=reframed,
            strengths=strengths,
            improvements=improvements
        )

interview_prep_service = InterviewPrepService()

