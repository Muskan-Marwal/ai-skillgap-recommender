import pytest
import os
import sys

# Ensure backend path is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.models.schemas import (
    SkillTier,
    ReadinessLabel,
    CandidateProfile,
    SkillEvidence,
    TrackedJobItem,
    JobProfile,
    WorkExperience,
    RankingWeights,
    FeedbackLog,
    AnswerScoreRequest,
    AnswerScoreResponse
)
from app.core.esco_graph import esco_graph
from app.services.parser import resume_parser
from app.services.db import db_service
from app.services.job_ingestion import job_ingestion_service
from app.services.matcher import matching_engine
from app.services.explainability import explainability_service
from app.services.roadmap import roadmap_service
from app.services.interview_prep import interview_prep_service
from app.services.fairness import fairness_audit_service
from app.services.resume_enhancer import resume_enhancer_service
from app.services.feedback import feedback_service
from eval_precision import compute_precision_at_k, compute_map_at_k

SAMPLE_RESUME_TEXT = """
Jane Doe
Email: jane.doe@example.com | Phone: (555) 019-2834 | Location: San Francisco, CA

PROFESSIONAL SUMMARY
Senior Software Engineer with 4.5+ years building scalable Python and FastAPI microservices, PostgreSQL databases, and Docker pipelines.

WORK EXPERIENCE
Senior Backend Engineer | Acme Technologies | Jan 2022 - Present
- Designed and maintained high-throughput REST APIs using Python, FastAPI, and PostgreSQL serving 2M daily requests.
- Deployed microservices on AWS with Docker and automated CI/CD pipelines via GitHub Actions.
- Optimized database indexing and Redis caching, reducing query latency by 45%.

Software Engineer | Globex Solutions | Mar 2020 - Dec 2021
- Developed RESTful backend services in Python and Django with PostgreSQL.
- Collaborated with frontend engineers utilizing React, JavaScript, and HTML/CSS.
- Authored automated tests using PyTest achieving 90%+ code coverage.

SKILLS
Languages: Python, JavaScript, TypeScript, SQL
Frameworks: FastAPI, Django, React, Next.js
Databases: PostgreSQL, Redis, MySQL
Cloud & Tools: Docker, AWS, Git, CI/CD, Linux
"""

def test_t1_resume_parsing_and_evidence_tiers():
    """T1: Parse resume and derive proficiency tiers from real evidence (years, roles, recency)."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_1")
    
    assert profile.profile_id == "test_usr_1"
    assert len(profile.skills) > 0
    assert len(profile.experiences) >= 2
    
    # Python was used in Acme (2022-Present) and Globex (2020-2021) -> Should be Proven
    python_skill = next((s for s in profile.skills if s.name == "Python"), None)
    assert python_skill is not None
    assert python_skill.tier == SkillTier.PROVEN
    assert "Proven — " in python_skill.evidence_str
    assert python_skill.years_experience >= 3.0
    assert python_skill.roles_count >= 2

    # Check that ESCO normalization works
    postgres_skill = next((s for s in profile.skills if s.name == "PostgreSQL"), None)
    assert postgres_skill is not None
    assert postgres_skill.tier in (SkillTier.PROVEN, SkillTier.PRACTICED)

def test_t2_candidate_profile_persistence():
    """T2: Candidate Profile Storage in local SQLite DB."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_persist")
    db_service.save_profile(profile)
    
    retrieved = db_service.get_profile("test_usr_persist")
    assert retrieved is not None
    assert retrieved.name == profile.name
    assert len(retrieved.skills) == len(profile.skills)
    assert retrieved.skills[0].evidence_str == profile.skills[0].evidence_str

def test_t3_scoped_live_job_ingestion():
    """T3: Scoped live job ingestion capped to a relevant pool."""
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=5)
    assert len(jobs) == 5
    assert all(len(j.required_skills) > 0 for j in jobs)
    assert jobs[0].is_remote is True
    
    # Check caching
    db_service.save_cached_jobs("Backend Developer", jobs)
    cached = db_service.get_cached_jobs("Backend Developer", limit=10)
    assert len(cached) >= 5

def test_t4_role_targeting_inference():
    """T4: Likely target role inferred from resume."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_role")
    assert profile.target_role_suggested is not None
    assert "Backend" in profile.target_role_suggested or "Engineer" in profile.target_role_suggested

def test_t5_matching_and_readiness_engine():
    """T5: Evidence-weighted matching with Ready, Developing, and Skill Gap thresholds."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_match")
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=5)
    
    matches = matching_engine.rank_jobs_for_candidate(profile, jobs)
    assert len(matches) == len(jobs)
    assert matches[0].match_score >= matches[-1].match_score
    assert matches[0].readiness in (ReadinessLabel.READY, ReadinessLabel.DEVELOPING, ReadinessLabel.SKILL_GAP)
    
    # Check tier weighting in matched skills
    for m in matches[0].matched_skills:
        assert m.evidence_str is not None
        assert m.weight > 0

def test_t6_explainable_skill_gap():
    """T6: Grounded explanation referencing candidate evidence and JD gaps."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_explain")
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=2)
    match = matching_engine.match_candidate_to_job(profile, jobs[0])
    
    explanation = explainability_service._generate_deterministic_explanation(profile, jobs[0], match)
    assert len(explanation) > 30
    assert "Candidate" in explanation or "demonstrates" in explanation

def test_t7_match_history():
    """T7: Match history persistence and retrieval."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_hist")
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=3)
    matches = matching_engine.rank_jobs_for_candidate(profile, jobs)
    
    hist_id = db_service.save_match_history(profile.profile_id, "Backend Developer", matches)
    assert hist_id is not None
    
    history = db_service.get_match_history(profile.profile_id)
    assert len(history) >= 1
    assert "results" in history[0]

def test_t8_adaptive_career_roadmap():
    """T8: Prerequisite-sequenced roadmap with free resources."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_road")
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=3)
    matches = matching_engine.rank_jobs_for_candidate(profile, jobs)
    
    roadmap = roadmap_service.generate_adaptive_roadmap(profile, matches)
    assert len(roadmap.stages) == 3
    assert roadmap.stages[0].stage_number == 1
    assert len(roadmap.stages[0].skills) > 0
    assert len(roadmap.stages[0].skills[0].resources) > 0
    assert any(domain in roadmap.stages[0].skills[0].resources[0].url.lower() for domain in ["freecodecamp", "youtube", "github", "kubernetes.io", "fastapi", "nextjs", "aws"])

def test_t9_interview_prep():
    """T9: Interview prep with calibrated technical Qs, STAR questions, and grounded FAQs."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_prep")
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=1)
    match = matching_engine.match_candidate_to_job(profile, jobs[0])
    
    prep = interview_prep_service.generate_interview_prep(profile, jobs[0], match)
    assert len(prep.technical_questions) > 0
    assert len(prep.star_questions) > 0
    assert len(prep.company_faqs) > 0
    assert "JD-Derived" in prep.company_faqs[0].source_type or "Verified" in prep.company_faqs[0].source_type

def test_t10_fairness_audit():
    """T10: Fairlearn proxy bias check on recommendations."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_fair")
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=4)
    
    report = fairness_audit_service.audit_recommendations(profile, jobs)
    assert report.is_fair is True
    assert len(report.proxy_checks) >= 3
    assert "Fairlearn" in report.summary

def test_t11_resume_enhancement_suite():
    """T11: ATS bullet rewrites, radar data, and free cert recommendations."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_enh")
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=1)
    match = matching_engine.match_candidate_to_job(profile, jobs[0])
    
    report = resume_enhancer_service.generate_enhancement_suite(profile, jobs[0], match)
    assert len(report.bullet_suggestions) > 0
    assert len(report.radar_data) == 6
    assert len(report.certifications) > 0

def test_t12_multi_objective_reranking():
    """T12: Dynamic re-ranking with custom weight sliders."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_slider")
    jobs = job_ingestion_service.generate_curated_scoped_jobs("Backend Developer", count=4)
    
    weights_skill_heavy = RankingWeights(skill_fit=0.90, location_fit=0.05, market_trend=0.03, growth_potential=0.02)
    weights_loc_heavy = RankingWeights(skill_fit=0.10, location_fit=0.80, market_trend=0.05, growth_potential=0.05)
    
    rank_skill = matching_engine.rank_jobs_for_candidate(profile, jobs, weights_skill_heavy)
    rank_loc = matching_engine.rank_jobs_for_candidate(profile, jobs, weights_loc_heavy)
    assert len(rank_skill) == len(rank_loc)

def test_t13_feedback_and_offline_eval():
    """T13: Feedback logging and precision calculation."""
    feedback = feedback_service.record_feedback("test_usr_1", "job_101", thumbs_up=True, applied=True, notes="Great fit")
    assert feedback.thumbs_up is True
    assert feedback.applied is True
    
    logs = feedback_service.get_all_feedback()
    assert len(logs) >= 1
    
    # Offline evaluation script logic
    recs = ["job1", "job2", "job3", "job4", "job5"]
    truths = ["job1", "job3"]
    p_at_5 = compute_precision_at_k(recs, truths, 5)
    assert p_at_5 == 0.4
    
    map_val = compute_map_at_k([recs], [truths], 5)
    assert map_val > 0.0

def test_fix4_interactive_answer_scoring():
    """Fix 4: Interactive Answer Scoring and Reframing."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_fix4")
    
    # Test short answer (Needs Work)
    req_short = AnswerScoreRequest(
        profile_id=profile.profile_id,
        question="How do you handle database scaling in PostgreSQL?",
        user_answer="I add indexes.",
        skill_targeted="PostgreSQL",
        difficulty="Advanced / Architectural"
    )
    res_short = interview_prep_service.score_and_reframe_answer(profile, req_short)
    assert res_short.score_value <= 5
    assert res_short.score_label == "Needs Work"
    assert len(res_short.improvements) >= 1
    assert "PostgreSQL" in res_short.reframed_answer or "experience" in res_short.reframed_answer
    
    # Test detailed answer (Strong)
    req_strong = AnswerScoreRequest(
        profile_id=profile.profile_id,
        question="In high-scale production systems using Python, how have you optimized concurrency?",
        user_answer=(
            "In my previous FastAPI microservices serving over 2M requests daily, I optimized concurrency by using "
            "asynchronous endpoints with asyncio, decoupling database writes using an async connection pool with asyncpg, "
            "and offloading background tasks via Celery and Redis. We achieved a 45% reduction in latency and maintained "
            "p99 response times under 80ms even under peak traffic bursts."
        ),
        skill_targeted="Python",
        difficulty="Advanced / Architectural"
    )
    res_strong = interview_prep_service.score_and_reframe_answer(profile, req_strong)
    assert res_strong.score_value >= 8
    assert res_strong.score_label == "Strong"
    assert len(res_strong.strengths) >= 1
    assert len(res_strong.reframed_answer) > 50

def test_fix3_roadmap_real_skills_grounding():
    """Fix 3: Verify Roadmap generates ONLY real ESCO-normalized skills, no generic filler."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_fix3")
    job = JobProfile(
        id="job_fix3",
        title="Senior Platform Engineer",
        company="Tech Corp",
        location="Remote",
        is_remote=True,
        description="Looking for expertise in Docker, Kubernetes, AWS, and PostgreSQL.",
        required_skills=["Docker", "Kubernetes", "AWS", "PostgreSQL"],
        preferred_skills=["CI/CD", "System Architecture"]
    )
    matches = matching_engine.rank_jobs_for_candidate(profile, [job])
    roadmap = roadmap_service.generate_adaptive_roadmap(profile, matches)
    
    assert len(roadmap.stages) == 3
    invalid_tokens = {"education", "design", "general", "skills", "experience", "summary", "requirements"}
    
    for stage in roadmap.stages:
        assert len(stage.skills) >= 1
        for sk in stage.skills:
            # Skill name must not be generic filler
            assert sk.skill_name.lower() not in invalid_tokens
            assert roadmap_service._is_valid_skill(sk.skill_name)
            # Resources must be genuine and skill-targeted
            assert len(sk.resources) >= 1
            for r in sk.resources:
                assert "http" in r.url
                assert len(r.title) > 5

def test_fix5_saved_and_applied_jobs_persistence():
    """Fix 5: Verify Saved and Applied jobs are properly added and tracked in CandidateProfile."""
    profile = resume_parser.parse_resume(SAMPLE_RESUME_TEXT.encode("utf-8"), "resume.txt", "test_usr_fix5")
    db_service.save_profile(profile)
    
    # Save a job
    saved_item = TrackedJobItem(
        job_id="job_999",
        title="Full Stack Developer",
        company="Stripe Scale",
        location="Remote",
        salary_range="$140,000",
        readiness="Ready"
    )
    profile.saved_jobs.append(saved_item)
    
    # Apply to a job
    applied_item = TrackedJobItem(
        job_id="job_888",
        title="Backend Engineer",
        company="CloudNet",
        location="Remote",
        salary_range="$150,000",
        readiness="Developing"
    )
    profile.applied_jobs.append(applied_item)
    
    db_service.save_profile(profile)
    
    # Reload from DB
    loaded = db_service.get_profile(profile.profile_id)
    assert len(loaded.saved_jobs) == 1
    assert loaded.saved_jobs[0].job_id == "job_999"
    assert loaded.saved_jobs[0].title == "Full Stack Developer"
    assert len(loaded.applied_jobs) == 1
    assert loaded.applied_jobs[0].job_id == "job_888"
    assert loaded.applied_jobs[0].company == "CloudNet"


# ─────────────────────────────────────────────────────────────
# MODULE A — Grounding Integrity Verification
# ─────────────────────────────────────────────────────────────

RESUME_ROLE_A = """
Jane Doe | jane@example.com | San Francisco, CA

PROFESSIONAL SUMMARY
Backend Engineer with 4+ years building Python APIs and microservices.

WORK EXPERIENCE
Senior Backend Engineer | Acme Technologies | Jan 2022 - Present
- Designed high-throughput REST APIs using Python, FastAPI, PostgreSQL.
- Deployed Docker-based microservices on AWS with CI/CD pipelines.

Software Engineer | Globex Solutions | Mar 2020 - Dec 2021
- Built RESTful backend services in Python with PostgreSQL.
- Wrote automated tests using PyTest with 90%+ code coverage.

SKILLS
Python, FastAPI, PostgreSQL, Docker, AWS, CI/CD, REST API, Redis
"""

RESUME_ROLE_B = """
Alex Smith | alex@example.com | New York, NY

PROFESSIONAL SUMMARY
Data Engineer with 5+ years building ETL pipelines and data warehouses.

WORK EXPERIENCE
Senior Data Engineer | DataCorp | Feb 2021 - Present
- Built Apache Spark ETL pipelines processing 10TB/day into Snowflake.
- Orchestrated workflows using Apache Airflow on AWS.

Data Engineer | Analytics Inc | Jun 2019 - Jan 2021
- Developed SQL transformations and dbt models for reporting.
- Managed PostgreSQL and Redshift warehouse operations.

SKILLS
Python, Apache Spark, Airflow, SQL, PostgreSQL, AWS
"""


def test_module_a1_bad_answer_scores_near_zero():
    """
    MODULE A Verification 1: bad answers ("idk", blank) must score <= 2 and
    get label "No Answer" with feedback stating no relevant content was given.
    A substantive answer must score >= 6.
    """
    profile = resume_parser.parse_resume(RESUME_ROLE_A.encode("utf-8"), "resume.txt", "test_modA1")

    # Test: "idk" -> near-zero score
    bad_req = AnswerScoreRequest(
        profile_id=profile.profile_id,
        question="How do you design a scalable API?",
        user_answer="idk",
        skill_targeted="Python"
    )
    bad_result = interview_prep_service.score_and_reframe_answer(profile, bad_req)
    assert bad_result.score_value <= 2, (
        f"'idk' answer should score <=2, got {bad_result.score_value}"
    )
    assert bad_result.score_label == "No Answer", (
        f"'idk' should label as 'No Answer', got '{bad_result.score_label}'"
    )
    assert ("no relevant content" in bad_result.feedback.lower()
            or "scores near zero" in bad_result.feedback.lower()
            or "near zero" in bad_result.feedback.lower()), (
        f"Feedback must explain no relevant content. Got: {bad_result.feedback}"
    )

    # Test: blank -> also near-zero
    blank_req = AnswerScoreRequest(
        profile_id=profile.profile_id,
        question="Explain connection pooling.",
        user_answer="   ",
        skill_targeted="PostgreSQL"
    )
    blank_result = interview_prep_service.score_and_reframe_answer(profile, blank_req)
    assert blank_result.score_value <= 2, (
        f"Blank answer should score <=2, got {blank_result.score_value}"
    )

    # Test: substantive answer -> >=6
    good_req = AnswerScoreRequest(
        profile_id=profile.profile_id,
        question="How do you optimize PostgreSQL queries at scale?",
        user_answer=(
            "I start with EXPLAIN ANALYZE to identify seq scans, then add appropriate "
            "indexes. At Acme I reduced p99 query latency from 400ms to 35ms by adding "
            "composite indexes and migrating hot queries to read replicas. I also use "
            "PgBouncer connection pooling to cap max connections under peak load."
        ),
        skill_targeted="PostgreSQL"
    )
    good_result = interview_prep_service.score_and_reframe_answer(profile, good_req)
    assert good_result.score_value >= 6, (
        f"Substantive answer should score >=6, got {good_result.score_value}"
    )


def test_module_a2_interview_questions_differ_between_roles():
    """
    MODULE A Verification 2: Interview questions for different role+company
    combinations must contain the specific role/company name in question text.
    Questions for two different jobs cannot be identical.
    """
    profile_a = resume_parser.parse_resume(RESUME_ROLE_A.encode("utf-8"), "resume.txt", "test_modA2a")
    profile_b = resume_parser.parse_resume(RESUME_ROLE_B.encode("utf-8"), "resume.txt", "test_modA2b")

    job_a = JobProfile(
        id="job_backend_modA",
        title="Senior Backend Engineer",
        company="StripeScale FinTech",
        description="Build high-throughput REST APIs and microservices in Python/FastAPI.",
        required_skills=["Python", "FastAPI", "PostgreSQL", "Docker", "REST API"]
    )
    job_b = JobProfile(
        id="job_data_modA",
        title="Staff Data Engineer",
        company="Snowflake Analytics Corp",
        description="Design ETL pipelines with Spark and orchestrate workflows with Airflow.",
        required_skills=["Apache Spark", "Airflow", "SQL", "PostgreSQL"]
    )

    match_a = matching_engine.match_candidate_to_job(profile_a, job_a)
    match_b = matching_engine.match_candidate_to_job(profile_b, job_b)

    prep_a = interview_prep_service.generate_interview_prep(profile_a, job_a, match_a)
    prep_b = interview_prep_service.generate_interview_prep(profile_b, job_b, match_b)

    q_texts_a = {q.question for q in prep_a.technical_questions}
    q_texts_b = {q.question for q in prep_b.technical_questions}

    # The sets cannot be identical
    assert q_texts_a != q_texts_b, "Interview questions must differ between roles"

    # Each question for job A must mention its specific context
    for q in prep_a.technical_questions:
        assert ("StripeScale" in q.question or "Senior Backend Engineer" in q.question), (
            f"Question should reference the specific role/company. Got: {q.question}"
        )

    # Each question for job B must mention its specific context
    for q in prep_b.technical_questions:
        assert ("Snowflake" in q.question or "Staff Data Engineer" in q.question), (
            f"Question should reference the specific role/company. Got: {q.question}"
        )


def test_module_a3_radar_and_certs_differ_between_jobs():
    """
    MODULE A Verification 3: Radar job requirements must differ between a
    Backend Engineer job (has explicit tech requirements) and a CEO sparse job
    (zero explicit tech skills -> all radar job bars must be 0).
    Both reports must be computed fresh per resume+job pair.
    """
    profile = resume_parser.parse_resume(RESUME_ROLE_A.encode("utf-8"), "resume.txt", "test_modA3")

    job_backend = JobProfile(
        id="job_be_modA",
        title="Senior Backend Engineer",
        company="Acme Corp",
        description="Build APIs in Python/FastAPI with PostgreSQL and Docker.",
        required_skills=["Python", "FastAPI", "PostgreSQL", "Docker", "CI/CD"],
        preferred_skills=["Redis", "AWS"]
    )
    job_sparse = JobProfile(
        id="job_ceo_modA",
        title="Chief Executive Officer",
        company="Growth Ventures",
        description="Lead company strategy, P&L, board relations, and executive team.",
        required_skills=[],
        preferred_skills=[]
    )

    match_be = matching_engine.match_candidate_to_job(profile, job_backend)
    match_ceo = matching_engine.match_candidate_to_job(profile, job_sparse)

    report_be = resume_enhancer_service.generate_enhancement_suite(profile, job_backend, match_be)
    report_ceo = resume_enhancer_service.generate_enhancement_suite(profile, job_sparse, match_ceo)

    be_reqs = {d["subject"]: d["jobRequirement"] for d in report_be.radar_data}
    ceo_reqs = {d["subject"]: d["jobRequirement"] for d in report_ceo.radar_data}

    # Backend job must have non-zero requirements in at least some tech categories
    assert any(v > 0 for v in be_reqs.values()), (
        "Backend job with explicit required_skills must show non-zero radar requirements"
    )

    # CEO job with empty required_skills must show 0 across ALL categories (no artificial floor)
    assert all(v == 0 for v in ceo_reqs.values()), (
        f"CEO job with no required_skills must show 0 in all radar categories. Got: {ceo_reqs}"
    )

    # The two radar profiles must differ
    assert be_reqs != ceo_reqs, "Radar must differ between Backend and CEO roles"

    # Both reports must have certs (computed fresh, not None/empty)
    assert len(report_be.certifications) > 0, "Backend report must have cert recommendations"
    assert len(report_ceo.certifications) > 0, "CEO report must have fallback cert recommendations"


# ─────────────────────────────────────────────────────────────
# MODULE B & C — Data Persistence, Isolation & Multi-Profile Switcher
# ─────────────────────────────────────────────────────────────

def test_module_b_and_c_multi_profile_isolation_and_persistence():
    """
    MODULE B & C Verification:
    1. Create Profile 1 (Jane Doe, Backend) and Profile 2 (Alex Smith, Data).
    2. Save & apply distinct jobs under Profile 1 vs Profile 2.
    3. Verify strict isolation: Profile 1 only contains Jane's skills & saved/applied jobs.
    4. Verify Profile 2 only contains Alex's skills & saved/applied jobs.
    5. Test match history is strictly scoped to each profile ID.
    6. Test clear-resume on Profile 1 leaves Profile 2 untouched.
    7. Test delete_profile on Profile 1 cleans Profile 1 records without touching Profile 2.
    """
    # 1. Create Profile 1
    p1 = resume_parser.parse_resume(RESUME_ROLE_A.encode("utf-8"), "resume1.txt", "usr_iso_1")
    p1.name = "Jane Doe"
    p1.target_role = "Senior Backend Engineer"
    p1.saved_jobs = [
        TrackedJobItem(
            job_id="job_p1_saved",
            title="Backend Lead",
            company="Stripe",
            readiness="Ready",
            salary_range="$170,000"
        )
    ]
    p1.applied_jobs = [
        TrackedJobItem(
            job_id="job_p1_applied",
            title="API Architect",
            company="Twilio",
            readiness="Developing",
            salary_range="$180,000"
        )
    ]
    db_service.save_profile(p1)

    # 2. Create Profile 2
    p2 = resume_parser.parse_resume(RESUME_ROLE_B.encode("utf-8"), "resume2.txt", "usr_iso_2")
    p2.name = "Alex Smith"
    p2.target_role = "Staff Data Engineer"
    p2.saved_jobs = [
        TrackedJobItem(
            job_id="job_p2_saved",
            title="Data Platform Lead",
            company="Snowflake",
            readiness="Ready",
            salary_range="$190,000"
        )
    ]
    p2.applied_jobs = [
        TrackedJobItem(
            job_id="job_p2_applied",
            title="ETL Architect",
            company="Databricks",
            readiness="Developing",
            salary_range="$200,000"
        )
    ]
    db_service.save_profile(p2)

    # Save match history for each
    jobs_be = job_ingestion_service.generate_curated_scoped_jobs("Backend Engineer", count=2)
    jobs_data = job_ingestion_service.generate_curated_scoped_jobs("Data Engineer", count=2)
    m1 = matching_engine.rank_jobs_for_candidate(p1, jobs_be)
    m2 = matching_engine.rank_jobs_for_candidate(p2, jobs_data)
    db_service.save_match_history(p1.profile_id, p1.target_role, m1)
    db_service.save_match_history(p2.profile_id, p2.target_role, m2)

    # 3. Retrieve Profile 1 & Profile 2 fresh from DB
    loaded_1 = db_service.get_profile("usr_iso_1")
    loaded_2 = db_service.get_profile("usr_iso_2")

    assert loaded_1 is not None and loaded_2 is not None

    # Isolation Check - Profile 1
    assert loaded_1.name == "Jane Doe"
    assert loaded_1.target_role == "Senior Backend Engineer"
    assert len(loaded_1.saved_jobs) == 1
    assert loaded_1.saved_jobs[0].job_id == "job_p1_saved"
    assert loaded_1.saved_jobs[0].company == "Stripe"
    assert len(loaded_1.applied_jobs) == 1
    assert loaded_1.applied_jobs[0].job_id == "job_p1_applied"
    assert loaded_1.applied_jobs[0].company == "Twilio"
    assert any(s.name == "FastAPI" for s in loaded_1.skills)

    # Isolation Check - Profile 2
    assert loaded_2.name == "Alex Smith"
    assert loaded_2.target_role == "Staff Data Engineer"
    assert len(loaded_2.saved_jobs) == 1
    assert loaded_2.saved_jobs[0].job_id == "job_p2_saved"
    assert loaded_2.saved_jobs[0].company == "Snowflake"
    assert len(loaded_2.applied_jobs) == 1
    assert loaded_2.applied_jobs[0].job_id == "job_p2_applied"
    assert loaded_2.applied_jobs[0].company == "Databricks"
    assert any(s.name in ("SQL", "PostgreSQL", "Python") for s in loaded_2.skills)

    # Cross-leak check: Profile 1 MUST NOT contain Profile 2's jobs
    assert not any(j.job_id == "job_p2_saved" for j in loaded_1.saved_jobs)
    assert not any(j.job_id == "job_p2_applied" for j in loaded_1.applied_jobs)
    assert not any(j.job_id == "job_p1_saved" for j in loaded_2.saved_jobs)
    assert not any(j.job_id == "job_p1_applied" for j in loaded_2.applied_jobs)

    # History Isolation Check
    hist_1 = db_service.get_match_history("usr_iso_1")
    hist_2 = db_service.get_match_history("usr_iso_2")
    assert len(hist_1) >= 1
    assert len(hist_2) >= 1
    assert all(h["profile_id"] == "usr_iso_1" for h in hist_1)
    assert all(h["profile_id"] == "usr_iso_2" for h in hist_2)

    # 4. Clear Resume on Profile 1 -> Profile 2 remains unaffected
    loaded_1.skills = []
    loaded_1.experiences = []
    db_service.save_profile(loaded_1)

    refreshed_1 = db_service.get_profile("usr_iso_1")
    refreshed_2 = db_service.get_profile("usr_iso_2")
    assert len(refreshed_1.skills) == 0
    assert len(refreshed_2.skills) > 0  # Profile 2 still has its skills!

    # 5. Delete Profile 1 -> Profile 2 remains fully intact
    db_service.delete_profile("usr_iso_1")
    assert db_service.get_profile("usr_iso_1") is None
    assert db_service.get_profile("usr_iso_2") is not None
    assert len(db_service.get_match_history("usr_iso_1")) == 0
    assert len(db_service.get_match_history("usr_iso_2")) >= 1


# ─────────────────────────────────────────────────────────────
# MODULE D & E — Industry/Role Hierarchy Scoping & Matching Logic
# ─────────────────────────────────────────────────────────────

RESUME_LEADERSHIP = """
Sarah Connor | sarah@example.com | San Francisco, CA

PROFESSIONAL SUMMARY
Engineering Executive with 8+ years leading cross-functional teams, driving corporate product strategy, and managing engineering organization P&L.

WORK EXPERIENCE
VP of Engineering | SaaS Scaleup Labs | Jan 2021 - Present
- Led engineering team of 45 engineers and 4 managers across cloud infrastructure and microservices.
- Managed stakeholder management and executive communications with board members.
- Drove strategic planning and set quarterly OKRs and KPIs.
- Owned department P&L management with $8M annual operating budget.

Engineering Manager | CloudScale Inc | Jan 2018 - Dec 2020
- Built and mentored a team of 12 backend and platform engineers.
- Partnered on product strategy and roadmap planning with product leadership.
- Established CI/CD pipelines and automated testing practices using Python and Docker.

SKILLS
Strategic Planning, Team Leadership, Stakeholder Management, P&L Management, OKR / KPI Setting, Product Strategy, Python, Docker
"""

def test_module_d_and_e_industry_scoping_and_sparse_matching():
    """
    MODULE D & E Verification:
    1. Scoping: Target role 'CEO' returns tech-leadership postings (Tech/SaaS scaleup), not unrelated industries.
    2. Leadership extraction: Extracts soft/managerial skills with real evidence tiers from resume text.
    3. Ranking: Role match outranks skill-only matches.
    4. Sparse JDs: Short postings infer role-appropriate skills labeled 'inferred, not explicit'.
    """
    # 1. Scoping to Tech Hierarchy
    ceo_jobs = job_ingestion_service.generate_curated_scoped_jobs("CEO", count=3)
    assert len(ceo_jobs) == 3
    assert all("Tech" in j.title or "Software" in j.title or "Developer" in j.title or "Platform" in j.title for j in ceo_jobs)
    assert any("Strategic Planning" in j.required_skills or "Team Leadership" in j.required_skills for j in ceo_jobs)

    # 2. Leadership & Soft Skill Extraction
    leader_profile = resume_parser.parse_resume(RESUME_LEADERSHIP.encode("utf-8"), "resume_lead.txt", "usr_lead_1")
    extracted_names = [s.name for s in leader_profile.skills]
    assert "Strategic Planning" in extracted_names
    assert "Team Leadership" in extracted_names
    assert "Stakeholder Management" in extracted_names

    # Check evidence tier for Team Leadership (used across 2 roles, 2018-present -> Proven or Practiced)
    team_lead_skill = next(s for s in leader_profile.skills if s.name == "Team Leadership")
    assert team_lead_skill.tier in (SkillTier.PROVEN, SkillTier.PRACTICED)

    # 3. Role + Skills Ranking (Role match primary factor)
    cand_be = CandidateProfile(
        profile_id="usr_be_cand",
        name="Backend Dev",
        target_role="Senior Backend Engineer",
        skills=[
            SkillEvidence(name="Python", normalized_name="Python", tier=SkillTier.PROVEN, evidence_str="Proven"),
            SkillEvidence(name="Git", normalized_name="Git", tier=SkillTier.PROVEN, evidence_str="Proven")
        ]
    )

    job_backend = JobProfile(
        id="job_be_rank",
        title="Senior Backend Engineer",
        company="CoreTech",
        description="Python backend position.",
        required_skills=["Python", "Git"]
    )
    job_frontend = JobProfile(
        id="job_fe_rank",
        title="Frontend React Developer",
        company="UIDesign Corp",
        description="Frontend position requiring Git and Python scripts.",
        required_skills=["Python", "Git"]
    )

    ranked = matching_engine.rank_jobs_for_candidate(cand_be, [job_frontend, job_backend])
    # The Backend job MUST rank first because candidate's target_role is 'Senior Backend Engineer'
    assert ranked[0].job_id == "job_be_rank", (
        f"Expected Backend job to outrank Frontend job for a Backend candidate. Top job was {ranked[0].job.title}"
    )

    # 4. Sparse JD Skill Inference & Explicit vs Inferred Labelling
    sparse_ceo_job = JobProfile(
        id="job_sparse_ceo",
        title="Chief Executive Officer",
        company="Stealth Ventures",
        description="Lead our high-growth startup into the future.",
        required_skills=[]  # Zero explicit skills
    )

    sparse_match = matching_engine.match_candidate_to_job(leader_profile, sparse_ceo_job)
    # Explanation must note inferred skills
    assert "inferred" in sparse_match.explanation.lower(), (
        f"Explanation for sparse JD should note inferred skills. Got: {sparse_match.explanation}"
    )
    # Matched or missing skills should contain inferred skills
    all_skills_mentioned = [m.skill for m in sparse_match.matched_skills] + sparse_match.missing_skills
    assert any("inferred" in s.lower() for s in all_skills_mentioned), (
        f"Skills in match result should be tagged with inferred flag. Got: {all_skills_mentioned}"
    )


# ─────────────────────────────────────────────────────────────
# MODULE F — Global Location Scoping
# ─────────────────────────────────────────────────────────────

@pytest.mark.anyio
async def test_module_f_global_location_scoping():
    """
    MODULE F Verification:
    1. Pre-fill location from resume (e.g. London or San Francisco).
    2. Change location from US to EU/UK, confirm job pool re-scopes and regional metadata/salaries reflect the selection.
    """
    # 1. Scoping to UK / London
    uk_jobs = job_ingestion_service.generate_curated_scoped_jobs("Senior Backend Engineer", location="London, UK", count=3)
    assert len(uk_jobs) == 3
    assert any("UK" in j.location or "London" in j.location for j in uk_jobs)
    assert any("£" in (j.salary_range or "") for j in uk_jobs)

    # 2. Scoping to EU / Germany
    eu_jobs = job_ingestion_service.generate_curated_scoped_jobs("Senior Backend Engineer", location="Berlin, Germany", count=3)
    assert len(eu_jobs) == 3
    assert any("EU" in j.location or "Germany" in j.location or "Berlin" in j.location for j in eu_jobs)
    assert any("€" in (j.salary_range or "") for j in eu_jobs)

    # 3. Scoping to US / San Francisco
    us_jobs = job_ingestion_service.generate_curated_scoped_jobs("Senior Backend Engineer", location="San Francisco, CA", count=3)
    assert len(us_jobs) == 3
    assert any("San Francisco" in j.location or "US" in j.location for j in us_jobs)
    assert any("$" in (j.salary_range or "") for j in us_jobs)

    # 4. Confirm job pool locations change when location is switched
    uk_locs = [j.location for j in uk_jobs]
    us_locs = [j.location for j in us_jobs]
    assert uk_locs != us_locs


# ─────────────────────────────────────────────────────────────
# MODULE G — Resume Tailoring Per Job (Non-Destructive + Tracked)
# ─────────────────────────────────────────────────────────────

def test_module_g_resume_tailoring_per_job():
    """
    MODULE G Verification:
    1. Candidate creates tailored copy of their resume for Job 1.
    2. Candidate creates tailored copy of their resume for Job 2.
    3. Candidate's original profile (skills, experiences, target_role) is 100% untouched.
    4. Both tailored versions are stored independently and retrievable.
    5. Track which tailored version was used for an application.
    """
    from app.services.resume_enhancer import resume_enhancer_service

    pid = "usr_tailor_test_1"
    original_skills = [
        SkillEvidence(name="Python", normalized_name="Python", tier=SkillTier.PROVEN, evidence_str="5 yrs building APIs"),
        SkillEvidence(name="PostgreSQL", normalized_name="PostgreSQL", tier=SkillTier.PROVEN, evidence_str="4 yrs DB design"),
        SkillEvidence(name="Docker", normalized_name="Docker", tier=SkillTier.PRACTICED, evidence_str="2 yrs containerization")
    ]
    original_experiences = [
        WorkExperience(
            title="Software Engineer",
            company="Legacy Systems Corp",
            start_date="2021",
            end_date="Present",
            is_current=True,
            years=3.0,
            description="Built microservices in Python and SQL.",
            skills_used=["Python", "PostgreSQL", "Docker"]
        )
    ]

    candidate = CandidateProfile(
        profile_id=pid,
        name="Alex Mercer",
        target_role="Senior Software Engineer",
        location_preference="Remote",
        experience_summary="Backend engineer with 3+ years experience.",
        skills=original_skills,
        experiences=original_experiences
    )
    db_service.save_profile(candidate)

    # Job 1: FinTech Scaleup
    job_fintech = JobProfile(
        id="job_fintech_101",
        title="Senior Backend Engineer",
        company="StripeScale FinTech",
        description="High throughput payment systems.",
        required_skills=["Python", "PostgreSQL", "FastAPI"]
    )
    match_1 = matching_engine.match_candidate_to_job(candidate, job_fintech)

    # Job 2: CloudScale AI
    job_cloud = JobProfile(
        id="job_cloud_202",
        title="Cloud Platform Engineer",
        company="CloudScale AI",
        description="Kubernetes, Docker and Cloud Infrastructure.",
        required_skills=["Docker", "AWS", "Kubernetes"]
    )
    match_2 = matching_engine.match_candidate_to_job(candidate, job_cloud)

    # 1. Generate Tailored Resume for Job 1
    tailored_1 = resume_enhancer_service.generate_tailored_resume(candidate, job_fintech, match_1)
    assert tailored_1.job_id == "job_fintech_101"
    assert "StripeScale FinTech" in tailored_1.job_company
    assert "Senior Backend Engineer" in tailored_1.job_title
    assert "Python" in tailored_1.reordered_skills

    # 2. Generate Tailored Resume for Job 2
    tailored_2 = resume_enhancer_service.generate_tailored_resume(candidate, job_cloud, match_2)
    assert tailored_2.job_id == "job_cloud_202"
    assert "CloudScale AI" in tailored_2.job_company
    assert "Cloud Platform Engineer" in tailored_2.job_title
    assert "Docker" in tailored_2.reordered_skills

    # 3. Store both tailored versions on candidate profile
    candidate.tailored_resumes.append(tailored_1)
    candidate.tailored_resumes.append(tailored_2)

    # Track application with linked tailored resume
    candidate.applied_jobs.append(TrackedJobItem(
        job_id="job_fintech_101",
        title="Senior Backend Engineer",
        company="StripeScale FinTech",
        tailored_resume_id=tailored_1.tailor_id
    ))
    db_service.save_profile(candidate)

    # 4. Verification from DB: Original Profile MUST be untouched
    loaded = db_service.get_profile(pid)
    assert loaded is not None
    assert loaded.name == "Alex Mercer"
    assert loaded.target_role == "Senior Software Engineer"
    assert len(loaded.skills) == 3
    assert [s.name for s in loaded.skills] == ["Python", "PostgreSQL", "Docker"]
    assert loaded.experiences[0].description == "Built microservices in Python and SQL."

    # 5. Verification from DB: Both tailored versions are independently saved & retrievable
    assert len(loaded.tailored_resumes) == 2
    saved_t1 = next(t for t in loaded.tailored_resumes if t.job_id == "job_fintech_101")
    saved_t2 = next(t for t in loaded.tailored_resumes if t.job_id == "job_cloud_202")
    assert saved_t1.job_company == "StripeScale FinTech"
    assert saved_t2.job_company == "CloudScale AI"
    assert saved_t1.tailor_id != saved_t2.tailor_id

    # 6. Verification: Application tracked specific tailored version
    assert len(loaded.applied_jobs) == 1
    assert loaded.applied_jobs[0].tailored_resume_id == saved_t1.tailor_id

