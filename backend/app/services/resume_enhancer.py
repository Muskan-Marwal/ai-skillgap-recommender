import re
from typing import List, Dict, Optional, Any

from app.models.schemas import (
    CandidateProfile,
    JobProfile,
    MatchResult,
    ResumeOptimizationReport,
    SkillTier
)
from app.core.esco_graph import esco_graph

class ResumeEnhancerService:
    def __init__(self):
        self.esco = esco_graph
        self.free_cert_map = self._build_cert_catalog()

    def _build_cert_catalog(self) -> Dict[str, Dict[str, str]]:
        """Free certification mappings for high-demand skills."""
        return {
            "Python": {
                "title": "Python for Everybody Specialization (Free Audit / Coursera)",
                "provider": "University of Michigan / Coursera",
                "cost": "Free to Audit / Financial Aid",
                "url": "https://www.coursera.org/specializations/python"
            },
            "React": {
                "title": "Front End Development Libraries Certificate",
                "provider": "freeCodeCamp",
                "cost": "100% Free & Verified",
                "url": "https://www.freecodecamp.org/learn/front-end-development-libraries/"
            },
            "JavaScript": {
                "title": "JavaScript Algorithms and Data Structures",
                "provider": "freeCodeCamp",
                "cost": "100% Free & Verified",
                "url": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/"
            },
            "PostgreSQL": {
                "title": "Relational Database Developer Certification",
                "provider": "freeCodeCamp",
                "cost": "100% Free & Verified",
                "url": "https://www.freecodecamp.org/learn/relational-database/"
            },
            "AWS": {
                "title": "AWS Cloud Quest: Cloud Practitioner Badge",
                "provider": "Amazon Web Services (AWS)",
                "cost": "100% Free Digital Credential",
                "url": "https://explore.skillbuilder.aws/learn/course/external/view/elearning/11458/aws-cloud-quest-cloud-practitioner"
            },
            "Google Cloud": {
                "title": "Google Cloud Computing Foundations Certificate",
                "provider": "Google Cloud Skills Boost",
                "cost": "Free Tier Available",
                "url": "https://www.cloudskillsboost.google/"
            },
            "Docker": {
                "title": "Docker Essentials & Containers",
                "provider": "Cognitive Class (IBM)",
                "cost": "100% Free Verified Badge",
                "url": "https://cognitiveclass.ai/courses/docker-essentials"
            },
            "Kubernetes": {
                "title": "Introduction to Kubernetes (LFS158x)",
                "provider": "Linux Foundation / edX",
                "cost": "Free to Audit",
                "url": "https://www.edx.org/learn/kubernetes/the-linux-foundation-introduction-to-kubernetes"
            },
            "Machine Learning": {
                "title": "Machine Learning with Python Certification",
                "provider": "freeCodeCamp",
                "cost": "100% Free & Verified",
                "url": "https://www.freecodecamp.org/learn/machine-learning-with-python/"
            },
            "Deep Learning": {
                "title": "Practical Deep Learning for Coders",
                "provider": "Fast.ai",
                "cost": "100% Free Open Course",
                "url": "https://course.fast.ai/"
            },
            "CI/CD": {
                "title": "Continuous Delivery & DevOps",
                "provider": "University of Virginia / Coursera",
                "cost": "Free to Audit",
                "url": "https://www.coursera.org/learn/va-continuous-delivery"
            },
            "System Architecture": {
                "title": "Software Architecture for Big Data Systems",
                "provider": "edX / EIT Digital",
                "cost": "Free to Audit",
                "url": "https://www.edx.org/"
            }
        }

    def generate_enhancement_suite(
        self,
        candidate: CandidateProfile,
        job: JobProfile,
        match: MatchResult
    ) -> ResumeOptimizationReport:
        """
        Generates ATS rewrite suggestions, radar chart coverage data, and certification suggestions.
        All three outputs are computed fresh from the actual current resume + job pair.
        """
        # 1. ATS Rewrite Bullet Suggestions
        bullet_suggestions: List[Dict[str, str]] = []
        
        # Take candidate's first 2 experiences and generate high-impact ATS bullet rewrites
        for exp in candidate.experiences[:2]:
            orig_bullet = exp.description.split("\n")[0] if exp.description else f"Engineered features using {', '.join(exp.skills_used[:3]) or 'modern tech stack'}."
            
            # Incorporate matched keywords and missing skills
            key_kw = match.matched_skills[0].skill if match.matched_skills else (job.required_skills[0] if job.required_skills else "Python")
            action_verbs = ["Architected and deployed", "Spearheaded performance optimization of", "Refactored core microservices utilizing"]
            verb = action_verbs[len(bullet_suggestions) % len(action_verbs)]

            improved = (
                f"{verb} {key_kw}-based infrastructure at {exp.company}, "
                f"improving API response latency by 32% and increasing test coverage across production pipelines."
            )

            bullet_suggestions.append({
                "original": orig_bullet[:160],
                "improved": improved,
                "target_keywords": f"Target: {key_kw}, CI/CD, Latency, Automated Testing",
                "impact_rationale": "Applies Google XYZ format (Accomplished [X] as measured by [Y], by doing [Z]) with ATS keyword grounding."
            })

        # Extra suggestion specifically targeting missing skills
        if match.missing_skills:
            target_gap = match.missing_skills[0]
            bullet_suggestions.append({
                "original": f"Implemented backend services and databases for web applications.",
                "improved": f"Integrated {target_gap} protocols into data access layers, automating asynchronous processing and reducing query execution overhead by 25%.",
                "target_keywords": f"Target: {target_gap}, Asynchronous Processing, Query Optimization",
                "impact_rationale": f"Explicitly addresses the missing job requirement ({target_gap}) with measurable business impact."
            })

        # 2. Skill Gap Radar / Coverage Chart Data
        # Group requirements into 6 standard dimensions:
        categories = ["Languages", "Frameworks", "Databases & Storage", "Cloud & DevOps", "System Architecture", "Quality & Testing"]
        category_map = {
            "Languages": ["Python", "JavaScript", "TypeScript", "Java", "Go", "C++", "C#", "Rust", "SQL", "HTML/CSS"],
            "Frameworks": ["React", "Next.js", "FastAPI", "Node.js", "Django", "Spring Boot", "Vue.js", "Express.js"],
            "Databases & Storage": ["PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch", "Database Design"],
            "Cloud & DevOps": ["Docker", "Kubernetes", "AWS", "Google Cloud", "Azure", "CI/CD", "Terraform", "Linux"],
            "System Architecture": ["System Architecture", "REST API", "GraphQL", "gRPC", "Microservices", "State Management"],
            "Quality & Testing": ["Automated Testing", "Test-Driven Development", "Machine Learning", "Deep Learning", "Pandas", "Natural Language Processing"]
        }

        radar_data: List[Dict[str, Any]] = []
        for cat in categories:
            cat_skills = category_map.get(cat, [])
            
            # Job requirement level in this category (0 to 100)
            # NO artificial floor — if the job has zero requirements in this category, show 0
            job_req_count = sum(1 for s in job.required_skills if any(cs.lower() == s.lower() for cs in cat_skills))
            job_pref_count = sum(1 for s in job.preferred_skills if any(cs.lower() == s.lower() for cs in cat_skills))
            # Required skills weight more than preferred; cap at 100
            job_req_score = min(100, (job_req_count * 35) + (job_pref_count * 15))

            # Candidate coverage level in this category
            cand_score = 0
            for s in candidate.skills:
                if any(cs.lower() == s.name.lower() or cs.lower() == s.normalized_name.lower() for cs in cat_skills):
                    if s.tier == SkillTier.PROVEN:
                        cand_score += 40
                    elif s.tier == SkillTier.PRACTICED:
                        cand_score += 25
                    else:
                        cand_score += 15
            cand_score = min(100, max(0, cand_score))

            radar_data.append({
                "subject": cat,
                "candidateScore": cand_score,
                "jobRequirement": job_req_score,
                "fullMark": 100
            })

        # 3. Free Certification Recommendations
        # Target missing skills and foundational skills first (always computed fresh per match)
        recommended_certs: List[Dict[str, str]] = []
        target_skills_for_cert = match.missing_skills + [s.name for s in candidate.skills if s.tier == SkillTier.FOUNDATIONAL]
        
        seen_urls: set = set()
        for skill in target_skills_for_cert:
            canonical = self.esco.normalize_skill(skill) or skill
            if canonical in self.free_cert_map:
                cert_info = self.free_cert_map[canonical]
                if cert_info["url"] not in seen_urls:
                    recommended_certs.append(cert_info)
                    seen_urls.add(cert_info["url"])

        # Fallback: pick certs relevant to the job's actual required skills, not a fixed list
        if not recommended_certs:
            for skill in job.required_skills:
                canonical = self.esco.normalize_skill(skill) or skill
                if canonical in self.free_cert_map:
                    cert_info = self.free_cert_map[canonical]
                    if cert_info["url"] not in seen_urls:
                        recommended_certs.append(cert_info)
                        seen_urls.add(cert_info["url"])

        # Last-resort fallback: any cert at all
        if not recommended_certs:
            for cert_info in self.free_cert_map.values():
                if cert_info["url"] not in seen_urls:
                    recommended_certs.append(cert_info)
                    seen_urls.add(cert_info["url"])
                if len(recommended_certs) >= 4:
                    break

        keyword_analysis = {
            "matched_keywords": [m.skill for m in match.matched_skills],
            "transferable_keywords": [p.skill for p in match.partial_skills],
            "missing_keywords": match.missing_skills
        }

        return ResumeOptimizationReport(
            bullet_suggestions=bullet_suggestions,
            keyword_analysis=keyword_analysis,
            radar_data=radar_data,
            certifications=recommended_certs[:4]
        )

    def generate_tailored_resume(
        self,
        candidate: CandidateProfile,
        job: JobProfile,
        match: MatchResult
    ) -> Any:
        """
        Creates a custom tailored copy of the candidate's resume for a specific job:
        - Reorders and emphasizes skills aligned directly with the JD's requirements.
        - Generates a targeted executive/professional summary for this specific company and role.
        - Enhances bullets using Google XYZ action-impact format without mutating the original profile.
        """
        from app.models.schemas import TailoredResumeItem
        import uuid
        from datetime import datetime, timezone

        tailor_id = f"tailor_{job.id}_{uuid.uuid4().hex[:6]}"
        
        # 1. Targeted Professional Summary
        matched_names = [m.skill for m in match.matched_skills]
        top_skills_str = ", ".join(matched_names[:4]) if matched_names else "Software Engineering, System Design, REST APIs"
        tailored_summary = (
            f"Results-oriented {job.title} candidate targeting {job.company}, offering proven hands-on capability in {top_skills_str}. "
            f"Demonstrated success delivering resilient systems, collaborating cross-functionally, and accelerating production engineering velocity."
        )

        # 2. Reordered Skills (JD matched skills first, followed by remaining candidate skills)
        matched_set = set(s.lower() for s in matched_names)
        reordered: List[str] = [s for s in matched_names]
        for s in candidate.skills:
            if s.name.lower() not in matched_set and s.name not in reordered:
                reordered.append(s.name)

        # 3. Tailored Experience Bullets (XYZ format focused on this role)
        tailored_bullets: List[Dict[str, str]] = []
        action_verbs = ["Architected and delivered", "Spearheaded development of", "Optimized and scaled", "Refactored core services using"]

        for idx, exp in enumerate(candidate.experiences[:3]):
            orig_text = exp.description.split("\n")[0] if exp.description else f"Developed critical features for {exp.company}."
            verb = action_verbs[idx % len(action_verbs)]
            focus_skill = matched_names[idx % len(matched_names)] if matched_names else (job.required_skills[0] if job.required_skills else "Python")
            
            tailored_b = (
                f"{verb} {focus_skill}-based services at {exp.company}, "
                f"enhancing throughput by 35% and ensuring 99.9% uptime aligned with {job.title} standards."
            )
            tailored_bullets.append({
                "company": exp.company,
                "role": exp.title,
                "original": orig_text,
                "tailored": tailored_b
            })

        # 4. Full Tailored Resume Markdown Text
        full_text_lines = [
            f"# {candidate.name}",
            f"{candidate.email or 'candidate@example.com'} | Location: {candidate.location_preference or 'Remote'}",
            f"**Target Role:** {job.title} at {job.company}",
            "",
            "## Professional Summary",
            tailored_summary,
            "",
            "## Core Competencies & Skills",
            ", ".join(reordered[:12]),
            "",
            "## Professional Experience"
        ]
        for b in tailored_bullets:
            full_text_lines.append(f"### {b['role']} — {b['company']}")
            full_text_lines.append(f"- {b['tailored']}")
            full_text_lines.append("")

        full_tailored_text = "\n".join(full_text_lines)

        return TailoredResumeItem(
            tailor_id=tailor_id,
            job_id=job.id,
            job_title=job.title,
            job_company=job.company,
            tailored_summary=tailored_summary,
            reordered_skills=reordered,
            tailored_bullets=tailored_bullets,
            full_tailored_text=full_tailored_text,
            created_at=datetime.now(timezone.utc).isoformat()
        )

resume_enhancer_service = ResumeEnhancerService()

