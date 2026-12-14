import uuid
import re
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.models.schemas import (
    CandidateProfile,
    TrackedJobItem,
    TailoredResumeItem,
    JobProfile,
    MatchResult,
    AdaptiveRoadmap,
    InterviewPrepKit,
    AnswerScoreRequest,
    AnswerScoreResponse,
    ScreeningStartRequest,
    ScreeningAnswerSubmission,
    ScreeningAnswer,
    ResumeScreening,
    FairnessAuditReport,
    ResumeOptimizationReport,
    RankingWeights,
    FeedbackLog
)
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
from app.services.screening import resume_screening_service, ScreeningEvaluatorUnavailable
from app.core.config import settings, screening_dev_bypass_enabled

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI Skill-Gap Analyzer and Job Recommender with Evidence-Weighted Profiling & Adaptive Career Roadmaps",
    version="1.0.0"
)

# CORS middleware for local frontend Next.js communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "app": settings.PROJECT_NAME, "version": "1.0.0"}


@app.get("/api/screening/evaluator-status")
async def screening_evaluator_status():
    status = await resume_screening_service.evaluator_status()
    status["dev_bypass_available"] = _dev_bypass_available()
    return status


def _dev_bypass_available() -> bool:
    return screening_dev_bypass_enabled()


def _has_completed_ai_screening(profile: CandidateProfile) -> bool:
    screening = profile.screening
    if screening and screening.dev_bypass and _dev_bypass_available():
        return True
    return bool(
        screening
        and screening.status == "completed"
        and screening.evaluation_version >= 1
        and screening.questions
        and all(any(a.question_id == q.question_id and a.accepted for a in screening.answers) for q in screening.questions)
    )


@app.post("/api/screening/{profile_id}/dev-bypass")
async def dev_bypass_resume_screening(profile_id: str):
    if not _dev_bypass_available():
        raise HTTPException(status_code=404, detail="Not found.")
    profile = db_service.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    profile.screening = ResumeScreening(
        questions=resume_screening_service.build_questions(profile),
        status="completed",
        attested_no_assistance=False,
        evaluation_version=2,
        allow_cloud_processing=False,
        dev_bypass=True,
        completed_at=datetime.now(timezone.utc).isoformat(),
    )
    profile.updated_at = datetime.now(timezone.utc).isoformat()
    db_service.save_profile(profile)
    return {
        "profile_id": profile.profile_id,
        "status": profile.screening.status,
        "screening": profile.screening,
        "current_index": 0,
    }


def _require_screened_profile(profile_id: str) -> CandidateProfile:
    profile = db_service.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    if not _has_completed_ai_screening(profile):
        raise HTTPException(status_code=403, detail="Complete the resume screening interview before using this feature.")
    return profile


def _refresh_empty_legacy_screening(profile: CandidateProfile) -> bool:
    """Switch unanswered, oversized active interviews to the current 5-question set."""
    screening = profile.screening
    if (
        screening
        and screening.status == "in_progress"
        and len(screening.questions) > 5
        and not screening.answers
    ):
        screening.questions = resume_screening_service.build_questions(profile)
        screening.evaluation_version = 2
        db_service.save_profile(profile)
        return True
    return False


@app.get("/api/screening/{profile_id}")
async def get_resume_screening(profile_id: str):
    profile = db_service.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    _refresh_empty_legacy_screening(profile)
    screening = profile.screening
    if screening and screening.status == "completed" and not _has_completed_ai_screening(profile):
        profile.screening = None
        db_service.save_profile(profile)
        screening = None
    return {
        "profile_id": profile_id,
        "status": screening.status if screening else "not_started",
        "screening": screening,
        "current_index": sum(1 for q in screening.questions if any(a.question_id == q.question_id and a.accepted for a in screening.answers)) if screening else 0,
    }


@app.post("/api/screening/start")
async def start_resume_screening(req: ScreeningStartRequest):
    profile = db_service.get_profile(req.profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    if not profile.raw_resume_text.strip():
        raise HTTPException(status_code=400, detail="Upload a resume before starting the screening interview.")
    _refresh_empty_legacy_screening(profile)
    if not req.attested_no_assistance:
        raise HTTPException(status_code=400, detail="Confirm that you will answer without AI-generated or outside assistance.")
    evaluator = await resume_screening_service.evaluator_status()
    if not req.allow_cloud_processing or not evaluator["ready"]:
        raise HTTPException(
            status_code=503,
            detail=("Gemini is unavailable or cloud processing was not approved. Configure GEMINI_API_KEY, "
                    "check that a configured model is available for this key, and approve cloud processing to continue."),
        )
    if profile.screening and profile.screening.evaluation_version >= 1:
        return {
            "profile_id": profile.profile_id,
            "status": profile.screening.status,
            "screening": profile.screening,
            "current_index": sum(1 for q in profile.screening.questions if any(a.question_id == q.question_id and a.accepted for a in profile.screening.answers)),
        }

    profile.screening = ResumeScreening(
        questions=resume_screening_service.build_questions(profile),
        attested_no_assistance=True,
        evaluation_version=2,
        allow_cloud_processing=req.allow_cloud_processing,
    )
    db_service.save_profile(profile)
    return {
        "profile_id": profile.profile_id,
        "status": profile.screening.status,
        "screening": profile.screening,
        "current_index": 0,
    }


@app.post("/api/screening/{profile_id}/answer")
async def submit_resume_screening_answer(profile_id: str, req: ScreeningAnswerSubmission):
    profile = db_service.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    screening = profile.screening
    if not screening or screening.status != "in_progress":
        raise HTTPException(status_code=409, detail="There is no active screening interview for this profile.")
    index = sum(1 for q in screening.questions if any(a.question_id == q.question_id and a.accepted for a in screening.answers))
    if index >= len(screening.questions):
        raise HTTPException(status_code=409, detail="All screening questions have already been answered.")
    if screening.questions[index].question_id != req.question_id:
        raise HTTPException(status_code=409, detail="Answer the current question before moving ahead.")
    answer = req.answer.strip()
    if len(re.findall(r"\b[\w'-]+\b", answer)) < 8:
        raise HTTPException(status_code=422, detail="Please answer in at least eight words with enough detail for screening.")

    try:
        evaluation = await resume_screening_service.evaluate_answer(
            screening.questions[index], answer, profile,
            {
                "elapsed_seconds": req.elapsed_seconds,
                "keystrokes": req.keystrokes,
                "backspace_count": req.backspace_count,
                "blocked_clipboard_actions": req.paste_attempts,
                "focus_loss_count": req.focus_loss_count,
            },
            screening.allow_cloud_processing,
        )
    except ScreeningEvaluatorUnavailable as exc:
        raise HTTPException(
            status_code=503,
            detail=("AI screening is unavailable; no answer was saved or approved. Check the Gemini API key, "
                    f"model access, and quota. Details: {exc}"),
        ) from exc

    writing_observations = []
    if re.search(r"\b([a-z]+)\s+\1\b", answer, re.I):
        writing_observations.append("Possible repeated word")
    if re.search(r"\bI\s+is\b", answer, re.I):
        writing_observations.append("Possible subject-verb agreement issue")
    if re.search(r"\bthere\s+is\s+(?:many|several|multiple|few)\b", answer, re.I):
        writing_observations.append("Possible subject-verb agreement issue")

    screening.answers.append(ScreeningAnswer(
        question_id=req.question_id,
        answer=answer,
        elapsed_seconds=req.elapsed_seconds,
        keystrokes=req.keystrokes,
        backspace_count=req.backspace_count,
        paste_attempts=req.paste_attempts,
        focus_loss_count=req.focus_loss_count,
        writing_observations=writing_observations,
        accepted=evaluation.accepted,
        review_score=evaluation.score,
        review_summary=evaluation.summary,
        review_concerns=evaluation.authenticity_concerns,
        review_dimensions={
            "relevance": evaluation.relevance,
            "coherence": evaluation.coherence,
            "factual_alignment": evaluation.factual_alignment,
            "evidence": evaluation.evidence,
            "authenticity": evaluation.authenticity,
        },
    ))
    if index + 1 == len(screening.questions) and evaluation.accepted:
        screening.status = "completed"
        screening.completed_at = datetime.now(timezone.utc).isoformat()
    profile.updated_at = datetime.now(timezone.utc).isoformat()
    db_service.save_profile(profile)
    return {
        "profile_id": profile.profile_id,
        "status": screening.status,
        "screening": screening,
        "current_index": index + (1 if evaluation.accepted else 0),
        "evaluation": evaluation,
    }

# ── Helper: infer role-appropriate skills for fallback job profiles ────────────
def _infer_skills_for_role(role: str) -> List[str]:
    """
    Returns a role-appropriate list of required skills for when a specific job
    isn't in the cache. Prevents all fallback jobs from showing Python/Docker/etc.
    regardless of the target role.
    """
    r = role.lower()
    if any(t in r for t in ["ceo", "cto", "vp", "chief", "president", "executive"]):
        return ["Strategic Planning", "Stakeholder Management", "Team Leadership",
                "OKR / KPI Setting", "P&L Ownership", "Communication", "Vision Setting"]
    if any(t in r for t in ["product manager", "product owner", "pm "]):
        return ["Product Strategy", "Roadmap Planning", "Stakeholder Management",
                "Agile", "User Research", "Data Analysis", "Communication"]
    if any(t in r for t in ["data engineer", "data pipeline", "etl"]):
        return ["Python", "SQL", "Apache Spark", "Airflow", "PostgreSQL",
                "Data Warehouse", "ETL", "dbt"]
    if any(t in r for t in ["data scientist", "ml engineer", "machine learning"]):
        return ["Python", "Machine Learning", "Deep Learning", "Pandas",
                "PyTorch", "SQL", "Statistics"]
    if any(t in r for t in ["frontend", "front-end", "ui engineer", "react"]):
        return ["React", "TypeScript", "Next.js", "CSS", "HTML/CSS",
                "Automated Testing", "REST API"]
    if any(t in r for t in ["devops", "sre", "platform", "infrastructure", "cloud"]):
        return ["Kubernetes", "Docker", "CI/CD", "AWS", "Terraform",
                "Linux", "Monitoring", "Python"]
    if any(t in r for t in ["security", "cybersec", "appsec"]):
        return ["Security Architecture", "Penetration Testing", "SIEM",
                "Python", "Cloud Security", "Compliance"]
    if any(t in r for t in ["qa", "quality", "test engineer", "sdet"]):
        return ["Automated Testing", "Test-Driven Development", "Python",
                "Selenium", "CI/CD", "REST API"]
    if any(t in r for t in ["manager", "director", "lead", "head of"]):
        return ["Team Leadership", "Strategic Planning", "Stakeholder Management",
                "Agile", "Communication", "Python", "System Architecture"]
    # Generic software engineering fallback
    return ["Python", "System Architecture", "REST API", "PostgreSQL",
            "Docker", "CI/CD", "Automated Testing"]

# ==========================================
# T1 & T4: Resume Parsing & Role Targeting
# ==========================================
@app.post("/api/resume/parse", response_model=CandidateProfile)
async def parse_resume_endpoint(
    file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    profile_id: Optional[str] = Form(None),
    manual_role: Optional[str] = Form(None),
    location_pref: Optional[str] = Form("Remote")
):
    pid = profile_id or f"usr_{uuid.uuid4().hex[:8]}"
    
    if file:
        content = await file.read()
        filename = file.filename or "resume.pdf"
        profile = resume_parser.parse_resume(content, filename, pid, manual_role)
    elif resume_text and resume_text.strip():
        content = resume_text.encode("utf-8")
        profile = resume_parser.parse_resume(content, "resume.txt", pid, manual_role)
    else:
        raise HTTPException(status_code=400, detail="Please upload a resume file (PDF/DOCX) or paste resume text.")

    if location_pref:
        profile.location_preference = location_pref

    # Persist candidate profile
    db_service.save_profile(profile)
    return profile

# ==========================================
# T2: Candidate Profile Persistence & Saved / Applied Jobs
# ==========================================
class JobActionRequest(BaseModel):
    profile_id: str
    job_id: str
    title: str
    company: str
    location: Optional[str] = "Remote"
    salary_range: Optional[str] = None
    readiness: Optional[str] = "Ready"
    url: Optional[str] = None
    action_type: str  # "save" or "apply"

@app.post("/api/profile/toggle-job-action", response_model=CandidateProfile)
async def toggle_job_action_endpoint(req: JobActionRequest):
    profile = _require_screened_profile(req.profile_id)

    item = TrackedJobItem(
        job_id=req.job_id,
        title=req.title,
        company=req.company,
        location=req.location,
        salary_range=req.salary_range,
        readiness=req.readiness,
        url=req.url,
        action_date=datetime.now(timezone.utc).isoformat()
    )

    if req.action_type == "save":
        existing_idx = next((i for i, j in enumerate(profile.saved_jobs) if j.job_id == req.job_id), None)
        if existing_idx is not None:
            profile.saved_jobs.pop(existing_idx)
        else:
            profile.saved_jobs.insert(0, item)
    elif req.action_type == "apply":
        existing_idx = next((i for i, j in enumerate(profile.applied_jobs) if j.job_id == req.job_id), None)
        if existing_idx is not None:
            profile.applied_jobs.pop(existing_idx)
        else:
            profile.applied_jobs.insert(0, item)
            db_service.log_feedback(FeedbackLog(profile_id=profile.profile_id, job_id=req.job_id, applied=True))

    profile.updated_at = datetime.now(timezone.utc).isoformat()
    db_service.save_profile(profile)
    return profile

@app.post("/api/profile/save", response_model=CandidateProfile)
async def save_profile_endpoint(profile: CandidateProfile):
    existing = db_service.get_profile(profile.profile_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Profile not found.")
    if not _has_completed_ai_screening(existing):
        raise HTTPException(status_code=403, detail="Complete the resume screening interview before editing this profile.")
    profile.screening = existing.screening
    db_service.save_profile(profile)
    return profile

@app.get("/api/profile/{profile_id}", response_model=CandidateProfile)
async def get_profile_endpoint(profile_id: str):
    profile = db_service.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Profile {profile_id} not found.")
    if profile.screening and profile.screening.status == "completed" and not _has_completed_ai_screening(profile):
        # Invalidate pre-review completions so candidates must complete the AI-reviewed flow.
        profile.screening = None
        db_service.save_profile(profile)
    return profile

@app.get("/api/profiles/recent")
async def list_recent_profiles():
    return db_service.list_recent_profiles()

class CreateProfileRequest(BaseModel):
    name: str = "New Candidate"
    target_role: Optional[str] = "Software Engineer"
    location_preference: Optional[str] = "Remote"

@app.post("/api/profile/create-empty", response_model=CandidateProfile)
async def create_empty_profile_endpoint(req: CreateProfileRequest):
    new_pid = f"usr_{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).isoformat()
    new_profile = CandidateProfile(
        profile_id=new_pid,
        name=req.name.strip() or "New Candidate",
        target_role=req.target_role or "Software Engineer",
        location_preference=req.location_preference or "Remote",
        created_at=now,
        updated_at=now
    )
    db_service.save_profile(new_profile)
    return new_profile

@app.delete("/api/profile/{profile_id}")
async def delete_profile_endpoint(profile_id: str):
    success = db_service.delete_profile(profile_id)
    return {"success": success, "profile_id": profile_id}

@app.post("/api/profile/{profile_id}/clear-resume", response_model=CandidateProfile)
async def clear_profile_resume_endpoint(profile_id: str):
    profile = db_service.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    profile.skills = []
    profile.experiences = []
    profile.projects = []
    profile.education = []
    profile.certifications = []
    profile.achievements = []
    profile.additional_resume_sections = {}
    profile.parsing_warnings = []
    profile.email = None
    profile.phone = None
    profile.github_url = None
    profile.linkedin_url = None
    profile.professional_summary = ""
    profile.screening = None
    profile.experience_summary = ""
    profile.raw_resume_text = ""
    profile.total_years_experience = 0.0
    profile.updated_at = datetime.now(timezone.utc).isoformat()
    db_service.save_profile(profile)
    return profile

# ==========================================
# T3 & T5: Scoped Job Ingestion & Matching
# ==========================================
class MatchRequest(BaseModel):
    profile_id: str
    target_role: Optional[str] = None
    location: Optional[str] = None
    weights: Optional[RankingWeights] = None

@app.post("/api/jobs/scoped", response_model=List[MatchResult])
async def get_scoped_matches(req: MatchRequest):
    profile = _require_screened_profile(req.profile_id)

    target_role = req.target_role or profile.target_role or "Software Engineer"
    loc = req.location or profile.location_preference or "Remote"
    
    # Update profile target role and location if changed
    updated = False
    if target_role != profile.target_role:
        profile.target_role = target_role
        updated = True
    if req.location and req.location != profile.location_preference:
        profile.location_preference = req.location
        updated = True
    if updated:
        db_service.save_profile(profile)

    # Scoped live job pull with location scoping
    jobs = await job_ingestion_service.get_scoped_jobs_for_role(target_role, location=loc, max_postings=40)
    
    # Evidence-weighted semantic ranking
    matches = matching_engine.rank_jobs_for_candidate(profile, jobs, req.weights)
    
    # Save match history run (T7)
    db_service.save_match_history(profile.profile_id, target_role, matches)
    
    return matches

# ==========================================
# T5 (Secondary Path): Single JD Manual Match
# ==========================================
class SingleJDMatchRequest(BaseModel):
    profile_id: str
    jd_title: str
    jd_company: str
    jd_text: str
    location: Optional[str] = "Remote"
    weights: Optional[RankingWeights] = None

@app.post("/api/jobs/manual-match", response_model=MatchResult)
async def match_single_jd_endpoint(req: SingleJDMatchRequest):
    profile = _require_screened_profile(req.profile_id)

    req_skills, pref_skills = job_ingestion_service._extract_skills_from_text(f"{req.jd_title}\n{req.jd_text}")
    
    job = JobProfile(
        id=f"manual_{uuid.uuid4().hex[:8]}",
        title=req.jd_title or "Target Position",
        company=req.jd_company or "Target Company",
        location=req.location or "Remote",
        is_remote=True,
        description=req.jd_text,
        required_skills=req_skills or ["Software Engineering"],
        preferred_skills=pref_skills,
        source="Manual JD Paste"
    )

    match = matching_engine.match_candidate_to_job(profile, job, req.weights)
    return match

# ==========================================
# T6: Explainable Skill-Gap Deep Dive
# ==========================================
class ExplainRequest(BaseModel):
    profile_id: str
    job_id: str

@app.post("/api/match/explain")
async def explain_match_endpoint(req: ExplainRequest):
    profile = _require_screened_profile(req.profile_id)

    # Find job in cache
    jobs = db_service.get_cached_jobs(profile.target_role or "Software Engineer", limit=100)
    job = next((j for j in jobs if j.id == req.job_id), None)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found in cache.")

    match = matching_engine.match_candidate_to_job(profile, job)
    grounded_explanation = await explainability_service.generate_grounded_explanation(profile, job, match)
    
    return {
        "job_id": job.id,
        "job_title": job.title,
        "company": job.company,
        "readiness": match.readiness,
        "match_score": match.match_score,
        "explanation": grounded_explanation,
        "matched_skills": match.matched_skills,
        "missing_skills": match.missing_skills,
        "partial_skills": match.partial_skills
    }

# ==========================================
# T12: Live Slider Re-ranking
# ==========================================
class RerankRequest(BaseModel):
    profile_id: str
    target_role: Optional[str] = None
    location: Optional[str] = None
    weights: RankingWeights

@app.post("/api/match/rerank", response_model=List[MatchResult])
async def rerank_matches_endpoint(req: RerankRequest):
    profile = _require_screened_profile(req.profile_id)

    target_role = req.target_role or profile.target_role or "Software Engineer"
    loc = req.location or profile.location_preference or "Remote"
    jobs = await job_ingestion_service.get_scoped_jobs_for_role(target_role, location=loc, max_postings=40)
    matches = matching_engine.rank_jobs_for_candidate(profile, jobs, req.weights)
    return matches

# ==========================================
# T7: Match History & Trends
# ==========================================
@app.get("/api/profile/{profile_id}/history")
async def get_match_history_endpoint(profile_id: str):
    _require_screened_profile(profile_id)
    history = db_service.get_match_history(profile_id)
    return {"profile_id": profile_id, "history": history}

# ==========================================
# T8: Long-Term Adaptive Career Roadmap
# ==========================================
@app.post("/api/roadmap/generate", response_model=AdaptiveRoadmap)
async def generate_roadmap_endpoint(profile_id: str = Body(..., embed=True)):
    profile = _require_screened_profile(profile_id)

    target_role = profile.target_role or "Software Engineer"
    jobs = await job_ingestion_service.get_scoped_jobs_for_role(target_role, max_postings=20)
    matches = matching_engine.rank_jobs_for_candidate(profile, jobs)
    
    roadmap = roadmap_service.generate_adaptive_roadmap(profile, matches)
    db_service.save_roadmap(profile_id, target_role, roadmap)
    return roadmap

@app.get("/api/roadmap/{profile_id}", response_model=AdaptiveRoadmap)
async def get_saved_roadmap_endpoint(profile_id: str):
    _require_screened_profile(profile_id)
    roadmap = db_service.get_roadmap(profile_id)
    if not roadmap:
        profile = db_service.get_profile(profile_id)
        if profile:
            return await generate_roadmap_endpoint(profile_id)
        raise HTTPException(status_code=404, detail="Roadmap not found.")
    return roadmap

# ==========================================
# T9: Interview Prep w/ JD + Grounded FAQs
# ==========================================
class PrepRequest(BaseModel):
    profile_id: str
    job_id: str

@app.post("/api/interview-prep/generate", response_model=InterviewPrepKit)
async def generate_interview_prep_endpoint(req: PrepRequest):
    profile = _require_screened_profile(req.profile_id)

    jobs = db_service.get_cached_jobs(profile.target_role or "Software Engineer", limit=100)
    job = next((j for j in jobs if j.id == req.job_id), None)
    if not job:
        # Fallback: infer role-appropriate skills from target role name
        target = profile.target_role or "Software Engineer"
        inferred_skills = _infer_skills_for_role(target)
        job = JobProfile(
            id=req.job_id,
            title=target,
            company="Target Company",
            description=(
                f"This is a {target} position. The role involves leading technical decisions, "
                f"collaborating with cross-functional teams, and driving high-impact outcomes "
                f"aligned with the organization's strategy and engineering roadmap."
            ),
            required_skills=inferred_skills
        )

    match = matching_engine.match_candidate_to_job(profile, job)
    prep = interview_prep_service.generate_interview_prep(profile, job, match)
    db_service.save_interview_prep(req.profile_id, req.job_id, prep)
    return prep

@app.get("/api/interview-prep/{profile_id}/{job_id}", response_model=InterviewPrepKit)
async def get_saved_prep_endpoint(profile_id: str, job_id: str):
    _require_screened_profile(profile_id)
    prep = db_service.get_interview_prep(profile_id, job_id)
    if not prep:
        return await generate_interview_prep_endpoint(PrepRequest(profile_id=profile_id, job_id=job_id))
    return prep

@app.post("/api/interview-prep/score-answer", response_model=AnswerScoreResponse)
async def score_interview_answer_endpoint(req: AnswerScoreRequest):
    profile = _require_screened_profile(req.profile_id)
    
    return interview_prep_service.score_and_reframe_answer(profile, req)

# ==========================================
# T10: Fairness Audit (Fairlearn)
# ==========================================
@app.post("/api/fairness/audit", response_model=FairnessAuditReport)
async def run_fairness_audit_endpoint(profile_id: str = Body(..., embed=True)):
    profile = _require_screened_profile(profile_id)

    target_role = profile.target_role or "Software Engineer"
    jobs = await job_ingestion_service.get_scoped_jobs_for_role(target_role, max_postings=20)
    audit_report = fairness_audit_service.audit_recommendations(profile, jobs)
    return audit_report

# ==========================================
# T11: Resume Enhancement Suite (ATS + Radar + Certs)
# ==========================================
class EnhanceRequest(BaseModel):
    profile_id: str
    job_id: Optional[str] = None

@app.post("/api/resume/enhance", response_model=ResumeOptimizationReport)
async def enhance_resume_endpoint(req: EnhanceRequest):
    profile = _require_screened_profile(req.profile_id)

    target_role = profile.target_role or "Software Engineer"
    jobs = await job_ingestion_service.get_scoped_jobs_for_role(target_role, max_postings=20)
    
    selected_job = jobs[0] if jobs else JobProfile(
        id="default_job",
        title=target_role,
        company="Industry Leader",
        description="Core software engineering position.",
        required_skills=["Python", "SQL", "Docker"]
    )
    if req.job_id:
        found = next((j for j in jobs if j.id == req.job_id), None)
        if found:
            selected_job = found

    match = matching_engine.match_candidate_to_job(profile, selected_job)
    report = resume_enhancer_service.generate_enhancement_suite(profile, selected_job, match)
    return report

class TailorResumeRequest(BaseModel):
    profile_id: str
    job_id: str
    weights: Optional[RankingWeights] = None

@app.post("/api/resume/tailor", response_model=TailoredResumeItem)
async def tailor_resume_endpoint(req: TailorResumeRequest):
    profile = _require_screened_profile(req.profile_id)
    
    # Find job in cache or curated
    jobs = db_service.get_cached_jobs(profile.target_role or "Software Engineer", limit=100)
    job = next((j for j in jobs if j.id == req.job_id), None)
    if not job:
        curated = job_ingestion_service.generate_curated_scoped_jobs(profile.target_role or "Software Engineer", location=profile.location_preference, count=10)
        job = next((j for j in curated if j.id == req.job_id), curated[0])
    
    match = matching_engine.match_candidate_to_job(profile, job, req.weights)
    tailored_item = await resume_enhancer_service.generate_tailored_resume_with_ai(profile, job, match)
    
    # Store tailored copy in profile.tailored_resumes (upsert by job_id) without modifying original profile
    profile.tailored_resumes = [t for t in profile.tailored_resumes if t.job_id != job.id]
    profile.tailored_resumes.append(tailored_item)
    
    # Link to applied or saved jobs if present
    for app_job in profile.applied_jobs:
        if app_job.job_id == job.id:
            app_job.tailored_resume_id = tailored_item.tailor_id
    for sav_job in profile.saved_jobs:
        if sav_job.job_id == job.id:
            sav_job.tailored_resume_id = tailored_item.tailor_id
            
    db_service.save_profile(profile)
    return tailored_item

@app.get("/api/profile/{profile_id}/tailored/{job_id}", response_model=Optional[TailoredResumeItem])
async def get_tailored_resume_endpoint(profile_id: str, job_id: str):
    profile = _require_screened_profile(profile_id)
    item = next((t for t in profile.tailored_resumes if t.job_id == job_id), None)
    return item

# ==========================================
# T13: Feedback Logging
# ==========================================

@app.post("/api/feedback", response_model=FeedbackLog)
async def log_feedback_endpoint(feedback: FeedbackLog):
    _require_screened_profile(feedback.profile_id)
    return feedback_service.record_feedback(
        profile_id=feedback.profile_id,
        job_id=feedback.job_id,
        thumbs_up=feedback.thumbs_up,
        applied=feedback.applied,
        notes=feedback.notes
    )

@app.get("/api/feedback")
async def get_feedback_endpoint(limit: int = 50):
    return feedback_service.get_all_feedback(limit=limit)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
