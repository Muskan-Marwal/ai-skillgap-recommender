import re
from typing import List, Dict, Optional, Any, Set

from app.models.schemas import (
    CandidateProfile,
    MatchResult,
    AdaptiveRoadmap,
    RoadmapStage,
    RoadmapSkill,
    RoadmapResource,
    SkillTier
)
from app.core.esco_graph import esco_graph

# Blacklist of non-skill noise tokens
INVALID_SKILL_TOKENS = {
    "education", "design", "general", "skills", "experience", "summary", 
    "requirements", "responsibilities", "degree", "bachelor", "master", 
    "work", "job", "candidate", "about us", "qualifications", "benefits"
}

class RoadmapService:
    def __init__(self):
        self.esco = esco_graph
        self.resource_catalog = self._build_resource_catalog()

    def _is_valid_skill(self, skill_name: str) -> bool:
        """Validates that a skill corresponds to a genuine, normalized ESCO technical/professional skill."""
        if not skill_name or not isinstance(skill_name, str):
            return False
        clean = skill_name.strip().lower()
        if clean in INVALID_SKILL_TOKENS or len(clean) < 2:
            return False
        # Must map to canonical ESCO skill
        canonical = self.esco.normalize_skill(skill_name)
        return bool(canonical and canonical.lower() not in INVALID_SKILL_TOKENS)

    def _get_canonical_name(self, skill_name: str) -> str:
        """Returns normalized canonical ESCO skill name."""
        return self.esco.normalize_skill(skill_name) or skill_name.strip()

    def _build_resource_catalog(self) -> Dict[str, List[RoadmapResource]]:
        """Curated free high-quality educational resources mapped per canonical ESCO skill."""
        return {
            "Python": [
                RoadmapResource(title="Scientific Computing with Python (freeCodeCamp)", url="https://www.freecodecamp.org/learn/scientific-computing-with-python/", type="freeCodeCamp", duration="300 hours"),
                RoadmapResource(title="Python Full Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=rfscVS0vtbw", type="YouTube", duration="4.5 hours")
            ],
            "JavaScript": [
                RoadmapResource(title="JavaScript Algorithms and Data Structures (freeCodeCamp)", url="https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures-v8/", type="freeCodeCamp", duration="300 hours"),
                RoadmapResource(title="JavaScript Full Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=PkZNo7MFNFg", type="YouTube", duration="3.5 hours")
            ],
            "TypeScript": [
                RoadmapResource(title="TypeScript for Beginners Handbook (freeCodeCamp)", url="https://www.freecodecamp.org/news/learn-typescript-beginners-guide/", type="freeCodeCamp", duration="Self-paced"),
                RoadmapResource(title="TypeScript Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=30LWjhZzg50", type="YouTube", duration="5 hours")
            ],
            "Java": [
                RoadmapResource(title="Java Programming Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=A74TOX803D0", type="YouTube", duration="9.5 hours"),
                RoadmapResource(title="Java Full Course (Bro Code YouTube)", url="https://www.youtube.com/watch?v=xk4_1vDrzzo", type="YouTube", duration="12 hours")
            ],
            "Spring Boot": [
                RoadmapResource(title="Spring Boot Tutorial for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=9SGDpanrc8U", type="YouTube", duration="2 hours"),
                RoadmapResource(title="Building an API with Spring Boot (Spring Official Guides)", url="https://spring.io/guides/tutorials/rest/", type="Docs", duration="Self-paced")
            ],
            "C++": [
                RoadmapResource(title="C++ Full Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=vLnPwxZdW4Y", type="YouTube", duration="4 hours"),
                RoadmapResource(title="Learn C++ Tutorial (LearnCpp)", url="https://www.learncpp.com/", type="Docs", duration="Self-paced")
            ],
            "C#": [
                RoadmapResource(title="Foundational C# with Microsoft Certification (freeCodeCamp)", url="https://www.freecodecamp.org/learn/foundational-c-sharp-with-microsoft/", type="freeCodeCamp", duration="35 hours"),
                RoadmapResource(title="C# Tutorial for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=GhQdlIFylQ8", type="YouTube", duration="4.5 hours")
            ],
            "Go": [
                RoadmapResource(title="Learn Go Programming (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=un6ZyFkqFKo", type="YouTube", duration="7 hours"),
                RoadmapResource(title="A Tour of Go (Go Official Interactive)", url="https://go.dev/tour/welcome/1", type="Docs", duration="Self-paced")
            ],
            "Rust": [
                RoadmapResource(title="Rust Programming Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=ygL_xcgkG5M", type="YouTube", duration="14 hours"),
                RoadmapResource(title="The Rust Programming Language Book", url="https://doc.rust-lang.org/book/", type="Docs", duration="Self-paced")
            ],
            "SQL": [
                RoadmapResource(title="Relational Database Certification (freeCodeCamp)", url="https://www.freecodecamp.org/learn/relational-database/", type="freeCodeCamp", duration="300 hours"),
                RoadmapResource(title="SQL Tutorial - Full Database Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=HXV3zeQKqGY", type="YouTube", duration="4.5 hours")
            ],
            "PostgreSQL": [
                RoadmapResource(title="PostgreSQL Tutorial for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=qw--VYLpxG4", type="YouTube", duration="4.5 hours"),
                RoadmapResource(title="PostgreSQL Exercises & Practice", url="https://pgexercises.com/", type="Docs", duration="Self-paced")
            ],
            "MySQL": [
                RoadmapResource(title="MySQL Database - Full Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=7S_tz1z_5bA", type="YouTube", duration="3 hours"),
                RoadmapResource(title="MySQL Official Tutorial", url="https://dev.mysql.com/doc/refman/8.0/en/tutorial.html", type="Docs", duration="Self-paced")
            ],
            "MongoDB": [
                RoadmapResource(title="MongoDB Full Tutorial (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=ofme2o29ngU", type="YouTube", duration="2 hours"),
                RoadmapResource(title="MongoDB University Free Learning Path", url="https://learn.mongodb.com/", type="Course", duration="Self-paced")
            ],
            "Redis": [
                RoadmapResource(title="Redis Crash Course (Traversy Media YouTube)", url="https://www.youtube.com/watch?v=jgpVdJB2sKQ", type="YouTube", duration="1 hour"),
                RoadmapResource(title="Redis Official University & Documentation", url="https://redis.io/docs/latest/develop/get-started/", type="Docs", duration="Self-paced")
            ],
            "React": [
                RoadmapResource(title="Front End Development Libraries Certification (freeCodeCamp)", url="https://www.freecodecamp.org/learn/front-end-development-libraries/", type="freeCodeCamp", duration="300 hours"),
                RoadmapResource(title="React Full Course 2024 (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=bMknfKXIFA8", type="YouTube", duration="12 hours")
            ],
            "Next.js": [
                RoadmapResource(title="Next.js Official Learn Course", url="https://nextjs.org/learn", type="Docs", duration="8 hours"),
                RoadmapResource(title="Next.js 14 Full Stack Tutorial (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=wm5gMKuwSYk", type="YouTube", duration="14 hours")
            ],
            "Vue.js": [
                RoadmapResource(title="Vue.js 3 Full Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=FXpIoQ_rT_c", type="YouTube", duration="3 hours"),
                RoadmapResource(title="Vue.js Official Interactive Tutorial", url="https://vuejs.org/tutorial/", type="Docs", duration="Self-paced")
            ],
            "Angular": [
                RoadmapResource(title="Angular for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=3qBXWUpoPHo", type="YouTube", duration="2 hours"),
                RoadmapResource(title="Angular Official Tutorial", url="https://angular.dev/tutorials/learn-angular", type="Docs", duration="Self-paced")
            ],
            "Tailwind CSS": [
                RoadmapResource(title="Tailwind CSS Full Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=ft30zcMlFao", type="YouTube", duration="4 hours"),
                RoadmapResource(title="Tailwind CSS Official Documentation", url="https://tailwindcss.com/docs", type="Docs", duration="Self-paced")
            ],
            "HTML/CSS": [
                RoadmapResource(title="Responsive Web Design Certification (freeCodeCamp)", url="https://www.freecodecamp.org/learn/2022/responsive-web-design/", type="freeCodeCamp", duration="300 hours"),
                RoadmapResource(title="HTML & CSS Full Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=mU6anWqZJcc", type="YouTube", duration="11 hours")
            ],
            "FastAPI": [
                RoadmapResource(title="FastAPI Official Documentation & Interactive Tutorial", url="https://fastapi.tiangolo.com/tutorial/", type="Docs", duration="Self-paced"),
                RoadmapResource(title="Python FastAPI Tutorial (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=0sOvCWFmrtA", type="YouTube", duration="19 hours")
            ],
            "Node.js": [
                RoadmapResource(title="Back End Development and APIs Certification (freeCodeCamp)", url="https://www.freecodecamp.org/learn/back-end-development-and-apis/", type="freeCodeCamp", duration="300 hours"),
                RoadmapResource(title="Node.js and Express.js Full Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=Oe421EPjeBE", type="YouTube", duration="8 hours")
            ],
            "Express.js": [
                RoadmapResource(title="Express.js Full Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=7H_QH9nipNs", type="YouTube", duration="4 hours"),
                RoadmapResource(title="Express.js Getting Started Guide", url="https://expressjs.com/en/starter/installing.html", type="Docs", duration="Self-paced")
            ],
            "Django": [
                RoadmapResource(title="Python Django 4 Full Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=F5mRW0jo-U4", type="YouTube", duration="4 hours"),
                RoadmapResource(title="Django Girls Tutorial", url="https://tutorial.djangogirls.org/", type="Docs", duration="Self-paced")
            ],
            "Flask": [
                RoadmapResource(title="Flask Course - Python Web Application Development (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=Z1RJmh_OqeA", type="YouTube", duration="4 hours"),
                RoadmapResource(title="Flask Official Tutorial", url="https://flask.palletsprojects.com/en/stable/tutorial/", type="Docs", duration="Self-paced")
            ],
            "REST API": [
                RoadmapResource(title="REST APIs for Beginners (freeCodeCamp)", url="https://www.freecodecamp.org/news/rest-api-design-best-practices-build-a-rest-api/", type="freeCodeCamp", duration="Self-paced"),
                RoadmapResource(title="RESTful Web API Design (Microsoft Learn)", url="https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design", type="Docs", duration="Self-paced")
            ],
            "GraphQL": [
                RoadmapResource(title="GraphQL Full Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=ed8SzALpx1Q", type="YouTube", duration="4 hours"),
                RoadmapResource(title="GraphQL Official Introduction & Tutorial", url="https://graphql.org/learn/", type="Docs", duration="Self-paced")
            ],
            "gRPC": [
                RoadmapResource(title="gRPC Crash Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=gnchfOojMk4", type="YouTube", duration="1.5 hours"),
                RoadmapResource(title="gRPC Quick Start & Core Concepts", url="https://grpc.io/docs/what-is-grpc/introduction/", type="Docs", duration="Self-paced")
            ],
            "Microservices": [
                RoadmapResource(title="Microservices Architecture (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=1xo-0gCVhTU", type="YouTube", duration="2 hours"),
                RoadmapResource(title="Microservices Pattern Guide (Chris Richardson)", url="https://microservices.io/patterns/index.html", type="Docs", duration="Self-paced")
            ],
            "Docker": [
                RoadmapResource(title="Docker for Beginners (freeCodeCamp)", url="https://www.freecodecamp.org/news/the-docker-handbook/", type="freeCodeCamp", duration="Self-paced"),
                RoadmapResource(title="Docker Tutorial for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=fqMOX6JJhGo", type="YouTube", duration="3 hours")
            ],
            "Kubernetes": [
                RoadmapResource(title="Kubernetes Course for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=X48VuDVv0do", type="YouTube", duration="4 hours"),
                RoadmapResource(title="Kubernetes Basics (Kubernetes Official Docs)", url="https://kubernetes.io/docs/tutorials/kubernetes-basics/", type="Docs", duration="Self-paced")
            ],
            "AWS": [
                RoadmapResource(title="AWS Certified Cloud Practitioner Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=SOTamWNgDKc", type="YouTube", duration="14 hours"),
                RoadmapResource(title="AWS Skill Builder Free Digital Training", url="https://explore.skillbuilder.aws/", type="Course", duration="Self-paced")
            ],
            "Google Cloud": [
                RoadmapResource(title="Google Cloud Digital Leader Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=UJRdnB44hnA", type="YouTube", duration="6 hours"),
                RoadmapResource(title="Google Cloud Free Tier & Architecture Center", url="https://cloud.google.com/architecture", type="Docs", duration="Self-paced")
            ],
            "Azure": [
                RoadmapResource(title="Microsoft Azure Fundamentals AZ-900 (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=NKEFW2WJb4A", type="YouTube", duration="3.5 hours"),
                RoadmapResource(title="Microsoft Azure Free Learning Paths", url="https://learn.microsoft.com/en-us/training/azure/", type="Course", duration="Self-paced")
            ],
            "CI/CD": [
                RoadmapResource(title="GitHub Actions CI/CD Tutorial (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=R8_veQiYBjI", type="YouTube", duration="3 hours"),
                RoadmapResource(title="Continuous Integration Guide (Martin Fowler)", url="https://martinfowler.com/articles/continuousIntegration.html", type="Docs", duration="Self-paced")
            ],
            "Terraform": [
                RoadmapResource(title="Terraform Course - Automate your AWS Cloud Infrastructure (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=SLB_c_ayRMo", type="YouTube", duration="2.5 hours"),
                RoadmapResource(title="HashiCorp Learn Terraform Tutorials", url="https://developer.hashicorp.com/terraform/tutorials", type="Docs", duration="Self-paced")
            ],
            "Git": [
                RoadmapResource(title="Git and GitHub for Beginners - Crash Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=RGOj5yH7evk", type="YouTube", duration="1 hour"),
                RoadmapResource(title="Pro Git Book (Free / Official)", url="https://git-scm.com/book/en/v2", type="Docs", duration="Self-paced")
            ],
            "Linux": [
                RoadmapResource(title="Linux Command Line Tutorial for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=ZtqB5_Nwg5w", type="YouTube", duration="5 hours"),
                RoadmapResource(title="The Linux Command Line (LinuxCommand.org)", url="https://linuxcommand.org/tlcl.php", type="Docs", duration="Self-paced")
            ],
            "Machine Learning": [
                RoadmapResource(title="Machine Learning with Python (freeCodeCamp)", url="https://www.freecodecamp.org/learn/machine-learning-with-python/", type="freeCodeCamp", duration="300 hours"),
                RoadmapResource(title="Practical Deep Learning for Coders (fast.ai)", url="https://course.fast.ai/", type="Course", duration="Self-paced")
            ],
            "Deep Learning": [
                RoadmapResource(title="Deep Learning with PyTorch for Beginners (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=GIsg-ZUy0MY", type="YouTube", duration="4 hours"),
                RoadmapResource(title="MIT 6.S191: Introduction to Deep Learning", url="http://introtodeeplearning.com/", type="Course", duration="Self-paced")
            ],
            "PyTorch": [
                RoadmapResource(title="PyTorch for Deep Learning Bootcamp (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=V_xro1bcAuA", type="YouTube", duration="24 hours"),
                RoadmapResource(title="PyTorch Official Beginner Tutorials", url="https://pytorch.org/tutorials/beginner/basics/intro.html", type="Docs", duration="Self-paced")
            ],
            "TensorFlow": [
                RoadmapResource(title="TensorFlow 2.0 Complete Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=tPYj3fFJGjk", type="YouTube", duration="7 hours"),
                RoadmapResource(title="TensorFlow Official Tutorials", url="https://www.tensorflow.org/tutorials", type="Docs", duration="Self-paced")
            ],
            "Natural Language Processing": [
                RoadmapResource(title="NLP with Transformers Course (Hugging Face)", url="https://huggingface.co/learn/nlp-course/chapter1/1", type="Course", duration="Self-paced"),
                RoadmapResource(title="Natural Language Processing with Python (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=X2vA-_bc3_o", type="YouTube", duration="5 hours")
            ],
            "Data Science": [
                RoadmapResource(title="Data Analysis with Python Certification (freeCodeCamp)", url="https://www.freecodecamp.org/learn/data-analysis-with-python/", type="freeCodeCamp", duration="300 hours"),
                RoadmapResource(title="Python for Data Science (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=LHBE6Q9XlzI", type="YouTube", duration="12 hours")
            ],
            "Pandas": [
                RoadmapResource(title="Data Analysis with Python Course - Numpy, Pandas, Matplotlib (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=r-uOLxNrNk8", type="YouTube", duration="4.5 hours"),
                RoadmapResource(title="10 Minutes to Pandas (Official User Guide)", url="https://pandas.pydata.org/docs/user_guide/10min.html", type="Docs", duration="Self-paced")
            ],
            "Vector Databases": [
                RoadmapResource(title="Vector Search and Embeddings Explained (freeCodeCamp)", url="https://www.freecodecamp.org/news/vector-embeddings-and-vector-databases-explained/", type="freeCodeCamp", duration="Self-paced"),
                RoadmapResource(title="Building RAG with Vector DBs (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=2TJxpyO3ei4", type="YouTube", duration="2 hours")
            ],
            "Automated Testing": [
                RoadmapResource(title="Python Pytest Testing Tutorial (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=byaxg00Gf9I", type="YouTube", duration="1.5 hours"),
                RoadmapResource(title="Testing JavaScript Applications (freeCodeCamp)", url="https://www.freecodecamp.org/news/testing-react-apps-with-jest-and-react-testing-library/", type="freeCodeCamp", duration="Self-paced")
            ],
            "Test-Driven Development": [
                RoadmapResource(title="Test-Driven Development (TDD) in Python Tutorial", url="https://www.freecodecamp.org/news/test-driven-development-what-it-is-and-what-it-is-not/", type="freeCodeCamp", duration="Self-paced"),
                RoadmapResource(title="TDD by Example - Core Principles (Martin Fowler)", url="https://martinfowler.com/bliki/TestDrivenDevelopment.html", type="Docs", duration="Self-paced")
            ],
            "System Architecture": [
                RoadmapResource(title="System Design Primer (GitHub / Donne Martin)", url="https://github.com/donnemartin/system-design-primer", type="Docs", duration="Self-paced"),
                RoadmapResource(title="System Design Interview (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=m8Icp_Cid5o", type="YouTube", duration="6 hours")
            ],
            "Database Design": [
                RoadmapResource(title="Database Design Course (freeCodeCamp YouTube)", url="https://www.youtube.com/watch?v=ztHopE5Wnpc", type="YouTube", duration="8 hours"),
                RoadmapResource(title="Relational Database Schema Design Best Practices", url="https://www.freecodecamp.org/news/database-design-and-modeling-best-practices/", type="Docs", duration="Self-paced")
            ],
            "Agile Methodologies": [
                RoadmapResource(title="Agile Project Management Handbook (Atlassian)", url="https://www.atlassian.com/agile", type="Docs", duration="Self-paced"),
                RoadmapResource(title="Scrum in 20 Minutes (YouTube)", url="https://www.youtube.com/watch?v=2Vt7Ik8Ublw", type="YouTube", duration="20 mins")
            ]
        }

    def _get_resources_for_skill(self, skill_name: str) -> List[RoadmapResource]:
        canonical = self._get_canonical_name(skill_name)
        if canonical in self.resource_catalog:
            return self.resource_catalog[canonical]

        clean_encoded = re.sub(r"\s+", "+", canonical)
        return [
            RoadmapResource(
                title=f"{canonical} Tutorial on freeCodeCamp",
                url=f"https://www.freecodecamp.org/news/search/?query={clean_encoded}",
                type="freeCodeCamp",
                duration="Self-paced"
            ),
            RoadmapResource(
                title=f"{canonical} Full Tutorial (YouTube)",
                url=f"https://www.youtube.com/results?search_query={clean_encoded}+full+tutorial+course",
                type="YouTube",
                duration="Video Series"
            )
        ]

    def generate_adaptive_roadmap(
        self,
        candidate: CandidateProfile,
        top_matches: List[MatchResult]
    ) -> AdaptiveRoadmap:
        """
        Builds a multi-stage career roadmap strictly grounded in the candidate's actual
        missing_skills and partial_skills, prioritizing Foundational gaps first,
        then moving to Practiced -> Proven mastery, and finally Advanced Architecture.
        """
        # Map existing candidate skills by canonical lowercase
        candidate_skills_by_norm: Dict[str, Any] = {}
        for s in candidate.skills:
            norm_key = self._get_canonical_name(s.normalized_name).lower()
            candidate_skills_by_norm[norm_key] = s

        # Extract genuine missing and partial skills from top matches
        frequent_missing: Dict[str, int] = {}
        frequent_partial: Dict[str, int] = {}

        for m in top_matches[:5]:
            for gap in m.missing_skills:
                if self._is_valid_skill(gap):
                    canon = self._get_canonical_name(gap)
                    frequent_missing[canon] = frequent_missing.get(canon, 0) + 1

            for p in m.partial_skills:
                skill_name = p.skill if hasattr(p, "skill") else str(p)
                if self._is_valid_skill(skill_name):
                    canon = self._get_canonical_name(skill_name)
                    frequent_partial[canon] = frequent_partial.get(canon, 0) + 1

        sorted_missing = sorted(frequent_missing.keys(), key=lambda k: -frequent_missing[k])
        sorted_partial = sorted(frequent_partial.keys(), key=lambda k: -frequent_partial[k])

        # Candidate's existing verified skill tiers
        foundational_skills = [
            self._get_canonical_name(s.name) for s in candidate.skills 
            if s.tier == SkillTier.FOUNDATIONAL and self._is_valid_skill(s.name)
        ]
        practiced_skills = [
            self._get_canonical_name(s.name) for s in candidate.skills 
            if s.tier == SkillTier.PRACTICED and self._is_valid_skill(s.name)
        ]

        # Stage 1: Immediate Foundational Gap Closing
        # Primary: Missing skills with high frequency + Candidate's Foundational skills
        stage1_candidates: List[str] = []
        for s in sorted_missing:
            if s not in stage1_candidates:
                stage1_candidates.append(s)
        for s in foundational_skills:
            if s not in stage1_candidates:
                stage1_candidates.append(s)

        # Fallback technical domains if candidate has 100% match or empty gaps
        if not stage1_candidates:
            stage1_candidates = ["Automated Testing", "Docker", "Database Design"]

        stage1_skill_names = [s for s in stage1_candidates if self._is_valid_skill(s)][:3]

        stage1_skills = [
            RoadmapSkill(
                skill_name=name,
                current_tier=candidate_skills_by_norm.get(name.lower(), None).tier if name.lower() in candidate_skills_by_norm else None,
                target_tier=SkillTier.PRACTICED,
                priority="Immediate / High Priority",
                why_needed=f"Critical requirement identified across {frequent_missing.get(name, 1)} target job opening(s).",
                resources=self._get_resources_for_skill(name)
            )
            for name in stage1_skill_names
        ]

        # Stage 2: Core Engineering & Practiced Mastery (Transition to Proven)
        # Primary: Partial skills + Practiced skills from resume + remaining missing skills
        stage2_candidates: List[str] = []
        for s in sorted_partial:
            if s not in stage1_skill_names and s not in stage2_candidates:
                stage2_candidates.append(s)
        for s in practiced_skills:
            if s not in stage1_skill_names and s not in stage2_candidates:
                stage2_candidates.append(s)
        for s in sorted_missing:
            if s not in stage1_skill_names and s not in stage2_candidates:
                stage2_candidates.append(s)

        if not stage2_candidates:
            stage2_candidates = ["PostgreSQL", "REST API", "CI/CD"]

        stage2_skill_names = [s for s in stage2_candidates if self._is_valid_skill(s)][:3]

        stage2_skills = [
            RoadmapSkill(
                skill_name=name,
                current_tier=candidate_skills_by_norm.get(name.lower(), None).tier if name.lower() in candidate_skills_by_norm else SkillTier.PRACTICED,
                target_tier=SkillTier.PROVEN,
                priority="Medium / Core Mastery",
                why_needed=f"Elevating {name} to Proven tier unlocks Senior-level positioning and higher match score.",
                resources=self._get_resources_for_skill(name)
            )
            for name in stage2_skill_names
        ]

        # Stage 3: Staff / Advanced Systems & Cloud Architecture
        # Primary: System Architecture, Microservices, Kubernetes, Cloud (AWS/GCP), CI/CD
        stage3_pool = ["System Architecture", "Microservices", "Kubernetes", "AWS", "CI/CD", "Vector Databases"]
        stage3_candidates: List[str] = []
        for s in stage3_pool:
            if s not in stage1_skill_names and s not in stage2_skill_names:
                stage3_candidates.append(s)

        stage3_skill_names = [s for s in stage3_candidates if self._is_valid_skill(s)][:3]

        stage3_skills = [
            RoadmapSkill(
                skill_name=name,
                current_tier=candidate_skills_by_norm.get(name.lower(), None).tier if name.lower() in candidate_skills_by_norm else None,
                target_tier=SkillTier.PROVEN,
                priority="Long-Term / High Impact",
                why_needed=f"Crucial for technical leadership, high-concurrency systems design, and staff engineering.",
                resources=self._get_resources_for_skill(name)
            )
            for name in stage3_skill_names
        ]

        stages = [
            RoadmapStage(
                stage_number=1,
                title="Stage 1: Foundational Gap Closing & Core Prerequisites",
                estimated_weeks=4,
                focus_area="Immediate interview readiness & patching critical job gaps",
                skills=stage1_skills,
                milestone_project=f"Build an end-to-end prototype integrating {', '.join(stage1_skill_names[:2])} with automated unit tests.",
                stage_narrative=(
                    f"In this initial 4-week sprint, your objective is to resolve top prerequisite blockers ({', '.join(stage1_skill_names[:2])}). "
                    f"Completing this stage elevates your match readiness across multiple target openings."
                )
            ),
            RoadmapStage(
                stage_number=2,
                title="Stage 2: Production Mastery & Transition to Proven Tier",
                estimated_weeks=6,
                focus_area="Deepening practiced competencies into verifiable production track records",
                skills=stage2_skills,
                milestone_project=f"Deploy a scalable, high-throughput service with comprehensive CI/CD pipelines, caching, and {stage2_skill_names[0] if stage2_skill_names else 'database'} optimization.",
                stage_narrative=(
                    f"Stage 2 shifts your focus toward production scaling and robustness ({', '.join(stage2_skill_names[:2])}). "
                    f"You will establish proven evidence strings through live projects and measurable system benchmarks."
                )
            ),
            RoadmapStage(
                stage_number=3,
                title="Stage 3: Advanced Architecture & Technical Leadership",
                estimated_weeks=8,
                focus_area="Staff-level system design, distributed infrastructure, and observability",
                skills=stage3_skills,
                milestone_project="Architect and present a multi-region distributed system topology with automated failure recovery, rate-limiting, and telemetry.",
                stage_narrative=(
                    f"Stage 3 positions you at the top tier of candidate pools by mastering resilient distributed architectures ({', '.join(stage3_skill_names[:2])}), "
                    "cloud infrastructure orchestration, and high-level architectural decision-making."
                )
            )
        ]

        target_role = candidate.target_role or "Software Engineer"
        return AdaptiveRoadmap(
            candidate_id=candidate.profile_id,
            target_role=target_role,
            current_level=f"{candidate.total_years_experience:.1f} Years Experience ({len(candidate.skills)} Tracked Skills)",
            overall_narrative=(
                f"Personalized Career Roadmap for {candidate.name} targeting {target_role}. "
                f"Designed to sequence learning from immediate foundational gaps to production mastery and leadership-grade system design."
            ),
            stages=stages
        )

roadmap_service = RoadmapService()

