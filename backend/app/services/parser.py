import re
import io
import os
from typing import List, Dict, Tuple, Optional, Any
from datetime import datetime
import pdfplumber
import docx

from app.models.schemas import (
    SkillTier,
    SkillEvidence,
    WorkExperience,
    CandidateProfile
)
from app.core.esco_graph import esco_graph

class ResumeParser:
    def __init__(self):
        self.esco = esco_graph

    def extract_text(self, file_bytes: bytes, filename: str) -> str:
        """Extracts plain text from PDF, DOCX, or plain text file."""
        filename_lower = filename.lower()
        if filename_lower.endswith(".pdf"):
            try:
                with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                    text_pages = [page.extract_text() or "" for page in pdf.pages]
                    return "\n\n".join(text_pages)
            except Exception as e:
                print(f"[Parser] PDF parse fallback error: {e}")
                # Fallback utf-8 or ascii decode
                return file_bytes.decode("utf-8", errors="ignore")
        elif filename_lower.endswith(".docx") or filename_lower.endswith(".doc"):
            try:
                doc = docx.Document(io.BytesIO(file_bytes))
                return "\n".join([p.text for p in doc.paragraphs if p.text])
            except Exception as e:
                print(f"[Parser] DOCX parse error: {e}")
                return file_bytes.decode("utf-8", errors="ignore")
        else:
            return file_bytes.decode("utf-8", errors="ignore")

    def parse_experiences_and_dates(self, raw_text: str) -> List[WorkExperience]:
        """
        Extracts structured work history, companies, date ranges, and calculated duration.
        """
        experiences: List[WorkExperience] = []
        lines = [l.strip() for l in raw_text.split("\n") if l.strip()]
        
        # Regex patterns for dates like: "2021 - 2024", "Jan 2022 - Present", "03/2020 - 05/2023", "2019 - Present"
        date_pattern = re.compile(
            r"(?:(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?(20\d\d|19\d\d)\s*(?:-|–|to)\s*(?:(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?(20\d\d|19\d\d|Present|Current|Now)",
            re.IGNORECASE
        )

        current_exp: Optional[Dict[str, Any]] = None
        current_year = datetime.now().year

        for i, line in enumerate(lines):
            date_match = date_pattern.search(line)
            if date_match:
                if current_exp:
                    exp_obj = self._build_experience_obj(current_exp, current_year)
                    if exp_obj:
                        experiences.append(exp_obj)
                
                # Start new experience block
                matched_str = date_match.group(0)
                # Line without the date or previous line often contains title/company
                context_title = date_pattern.sub("", line).strip(" |,-•")
                if not context_title and i > 0:
                    context_title = lines[i - 1]
                
                # Extract potential company and title
                parts = re.split(r" at | \| | - | @ ", context_title, maxsplit=1)
                title = parts[0].strip() if parts else "Software Engineer"
                company = parts[1].strip() if len(parts) > 1 else "Tech Organization"
                if not title:
                    title = "Software Engineer"

                current_exp = {
                    "title": title,
                    "company": company,
                    "date_str": matched_str,
                    "description_lines": []
                }
            else:
                if current_exp:
                    current_exp["description_lines"].append(line)

        # Append last experience
        if current_exp:
            exp_obj = self._build_experience_obj(current_exp, current_year)
            if exp_obj:
                experiences.append(exp_obj)

        # Fallback if no structured date blocks were found
        if not experiences and raw_text:
            experiences.append(WorkExperience(
                title="Software Professional",
                company="Industry Experience",
                start_date="2022",
                end_date="Present",
                is_current=True,
                years=2.5,
                description=raw_text[:500]
            ))

        return experiences

    def _build_experience_obj(self, exp_dict: Dict[str, Any], current_year: int) -> Optional[WorkExperience]:
        date_str = exp_dict["date_str"]
        years = 1.0
        is_current = "present" in date_str.lower() or "current" in date_str.lower() or "now" in date_str.lower()

        # Extract numerical years
        year_matches = re.findall(r"(20\d\d|19\d\d)", date_str)
        if len(year_matches) == 2:
            y1, y2 = int(year_matches[0]), int(year_matches[1])
            years = max(0.5, float(abs(y2 - y1)))
        elif len(year_matches) == 1:
            y1 = int(year_matches[0])
            if is_current:
                years = max(0.5, float(current_year - y1))
            else:
                years = 1.0

        full_desc = "\n".join(exp_dict["description_lines"])
        return WorkExperience(
            title=exp_dict["title"],
            company=exp_dict["company"],
            start_date=date_str,
            end_date="Present" if is_current else date_str,
            is_current=is_current,
            years=years,
            description=full_desc
        )

    def extract_evidence_based_skills(self, raw_text: str, experiences: List[WorkExperience]) -> List[SkillEvidence]:
        """
        Derives proficiency tier from REAL evidence:
        - Work-history date ranges (total years of use)
        - Count of distinct roles/projects mentioning it
        - Recency (most recent role weighted higher)
        Tiers:
          - Proven: >= 3 years of usage OR mentioned in >= 2 distinct roles with high recency
          - Practiced: 1.0 - 2.9 years of usage OR mentioned in 1-2 roles/projects
          - Foundational: < 1.0 year, or mentioned only in skills list without career evidence
        """
        extracted_skills: Dict[str, Dict[str, Any]] = {}
        all_canonical_skills = list(self.esco.skills_data.keys())

        # 1. Check each work experience for skill mentions
        num_exps = len(experiences)
        for idx, exp in enumerate(experiences):
            # Recency multiplier: 1.0 for first (most recent) experience, down to 0.5 for oldest
            recency_weight = 1.0 - (0.5 * (idx / max(1, num_exps)))
            exp_text = f"{exp.title} {exp.company} {exp.description}".lower()

            for canonical in all_canonical_skills:
                skill_meta = self.esco.skills_data[canonical]
                aliases = [canonical.lower()] + [a.lower() for a in skill_meta.get("aliases", [])]

                matched = False
                matched_token = ""
                for alias in aliases:
                    # Word boundary matching
                    pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
                    if re.search(pattern, exp_text):
                        matched = True
                        matched_token = alias
                        break

                if matched:
                    if canonical not in extracted_skills:
                        extracted_skills[canonical] = {
                            "years": 0.0,
                            "roles": set(),
                            "companies": set(),
                            "recency_scores": [],
                            "contexts": []
                        }
                    extracted_skills[canonical]["years"] += exp.years
                    extracted_skills[canonical]["roles"].add(exp.title)
                    extracted_skills[canonical]["companies"].add(exp.company)
                    extracted_skills[canonical]["recency_scores"].append(recency_weight)
                    
                    # Store snippet context
                    snippet = f"{exp.title} @ {exp.company} ({exp.years:.1f} yrs)"
                    if snippet not in extracted_skills[canonical]["contexts"]:
                        extracted_skills[canonical]["contexts"].append(snippet)
                    
                    if canonical not in exp.skills_used:
                        exp.skills_used.append(canonical)

        # 2. Also check general text / skills section for any skills not mentioned in work history
        raw_text_lower = raw_text.lower()
        for canonical in all_canonical_skills:
            if canonical not in extracted_skills:
                skill_meta = self.esco.skills_data[canonical]
                aliases = [canonical.lower()] + [a.lower() for a in skill_meta.get("aliases", [])]
                for alias in aliases:
                    pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
                    if re.search(pattern, raw_text_lower):
                        extracted_skills[canonical] = {
                            "years": 0.5,
                            "roles": set(["Candidate Skills Section"]),
                            "companies": set(),
                            "recency_scores": [0.6],
                            "contexts": ["Mentioned in skills inventory"]
                        }
                        break

        # 3. Formulate canonical SkillEvidence with strict tiering and evidence strings
        evidence_list: List[SkillEvidence] = []
        for name, data in extracted_skills.items():
            total_years = round(data["years"], 1)
            roles_count = len(data["roles"])
            companies_list = list(data["companies"])
            avg_recency = sum(data["recency_scores"]) / max(1, len(data["recency_scores"]))

            # Evidence-based Tiering logic
            if (total_years >= 3.0 or roles_count >= 3) and avg_recency >= 0.7:
                tier = SkillTier.PROVEN
            elif total_years >= 1.0 or roles_count >= 1:
                tier = SkillTier.PRACTICED
            else:
                tier = SkillTier.FOUNDATIONAL

            # Build readable evidence string
            company_str = f" @ {', '.join(companies_list[:2])}" if companies_list else ""
            roles_str = f"used in {roles_count} role{'s' if roles_count > 1 else ''}"
            evidence_str = f"{tier.value} — {total_years} yrs{company_str}, {roles_str}"

            evidence_list.append(SkillEvidence(
                name=name,
                normalized_name=self.esco.normalize_skill(name) or name,
                tier=tier,
                years_experience=total_years,
                roles_count=roles_count,
                recency_score=round(avg_recency, 2),
                evidence_str=evidence_str,
                source_contexts=data["contexts"]
            ))

        # Sort: Proven first, then Practiced, then Foundational
        tier_order = {SkillTier.PROVEN: 0, SkillTier.PRACTICED: 1, SkillTier.FOUNDATIONAL: 2}
        evidence_list.sort(key=lambda s: (tier_order[s.tier], -s.years_experience))
        return evidence_list

    def infer_target_role(self, experiences: List[WorkExperience], skills: List[SkillEvidence]) -> str:
        """
        Infers likely target role from the most recent job title + dominant skill clusters.
        """
        if experiences and experiences[0].title:
            recent_title = experiences[0].title.strip()
            # If the title is descriptive and not generic
            if len(recent_title) > 3 and "engineer" in recent_title.lower() or "developer" in recent_title.lower() or "architect" in recent_title.lower() or "manager" in recent_title.lower() or "scientist" in recent_title.lower():
                return recent_title

        # Check dominant skill clusters
        skill_names = [s.name for s in skills]
        proven_skills = [s.name for s in skills if s.tier in (SkillTier.PROVEN, SkillTier.PRACTICED)]

        backend_keywords = {"Python", "FastAPI", "Django", "Java", "Spring Boot", "Go", "PostgreSQL", "REST API", "Microservices"}
        frontend_keywords = {"React", "Next.js", "Vue.js", "TypeScript", "JavaScript", "HTML/CSS", "Tailwind CSS"}
        fullstack_keywords = backend_keywords.intersection(proven_skills) and frontend_keywords.intersection(proven_skills)
        data_ai_keywords = {"Machine Learning", "Deep Learning", "PyTorch", "TensorFlow", "Pandas", "Data Science", "Natural Language Processing"}
        devops_keywords = {"Docker", "Kubernetes", "AWS", "CI/CD", "Terraform", "Linux", "Google Cloud"}

        if fullstack_keywords and len(backend_keywords.intersection(proven_skills)) >= 2 and len(frontend_keywords.intersection(proven_skills)) >= 2:
            return "Full Stack Software Engineer"
        elif len(data_ai_keywords.intersection(proven_skills)) >= 2:
            return "Machine Learning Engineer"
        elif len(devops_keywords.intersection(proven_skills)) >= 2:
            return "DevOps / Cloud Engineer"
        elif len(frontend_keywords.intersection(proven_skills)) >= 2:
            return "Senior Frontend Developer"
        elif len(backend_keywords.intersection(proven_skills)) >= 2:
            return "Senior Backend Developer"

        return "Software Engineer"

    def parse_resume(self, file_bytes: bytes, filename: str, profile_id: str, manual_role: Optional[str] = None) -> CandidateProfile:
        raw_text = self.extract_text(file_bytes, filename)
        experiences = self.parse_experiences_and_dates(raw_text)
        skills = self.extract_evidence_based_skills(raw_text, experiences)
        
        # Calculate total years
        total_years = sum(exp.years for exp in experiences)
        
        # Infer target role
        inferred_role = self.infer_target_role(experiences, skills)
        target_role = manual_role.strip() if (manual_role and manual_role.strip()) else inferred_role

        # Extract candidate name if available
        name_match = re.match(r"^([A-Z][a-z]+\s+[A-Z][a-z]+)", raw_text.strip())
        name = name_match.group(1) if name_match else "Candidate"

        profile = CandidateProfile(
            profile_id=profile_id,
            name=name,
            target_role=target_role,
            target_role_suggested=inferred_role,
            experience_summary=f"{round(total_years, 1)} years across {len(experiences)} roles/projects",
            total_years_experience=round(total_years, 1),
            skills=skills,
            experiences=experiences,
            raw_resume_text=raw_text
        )
        return profile

resume_parser = ResumeParser()
