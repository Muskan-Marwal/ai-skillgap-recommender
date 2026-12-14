from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from enum import Enum

class SkillTier(str, Enum):
    FOUNDATIONAL = "Foundational"
    PRACTICED = "Practiced"
    PROVEN = "Proven"

class ReadinessLabel(str, Enum):
    READY = "Ready"
    DEVELOPING = "Developing"
    SKILL_GAP = "Skill Gap"

class SkillEvidence(BaseModel):
    name: str
    normalized_name: str
    tier: SkillTier
    years_experience: float = 0.0
    roles_count: int = 0
    recency_score: float = 1.0  # 1.0 if most recent role, decays for older roles
    evidence_str: str  # e.g., "Proven — 3.5 yrs @ Acme Corp & Globex, used across 3 projects (active 2023-2025)"
    source_contexts: List[str] = Field(default_factory=list)

class WorkExperience(BaseModel):
    title: str
    company: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool = False
    years: float = 1.0
    description: str = ""
    skills_used: List[str] = Field(default_factory=list)

class ResumeProject(BaseModel):
    title: str
    description: str = ""
    timeframe: Optional[str] = None
    skills: List[str] = Field(default_factory=list)

class ScreeningQuestion(BaseModel):
    question_id: str
    category: str
    prompt: str
    resume_item: Optional[str] = None

class ScreeningAnswer(BaseModel):
    question_id: str
    answer: str
    elapsed_seconds: float = 0.0
    keystrokes: int = 0
    backspace_count: int = 0
    paste_attempts: int = 0
    focus_loss_count: int = 0
    writing_observations: List[str] = Field(default_factory=list)
    accepted: bool = False
    review_score: int = 0
    review_summary: str = ""
    review_concerns: List[str] = Field(default_factory=list)
    review_dimensions: Dict[str, int] = Field(default_factory=dict)
    submitted_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ScreeningEvaluation(BaseModel):
    accepted: bool
    score: int = Field(ge=0, le=100)
    relevance: int = Field(ge=0, le=5)
    coherence: int = Field(ge=0, le=5)
    factual_alignment: int = Field(ge=0, le=5)
    evidence: int = Field(ge=0, le=5)
    authenticity: int = Field(ge=0, le=5)
    authenticity_concerns: List[str] = Field(default_factory=list)
    summary: str
    revision_guidance: str

class ResumeScreening(BaseModel):
    status: Literal["in_progress", "completed"] = "in_progress"
    questions: List[ScreeningQuestion] = Field(default_factory=list)
    answers: List[ScreeningAnswer] = Field(default_factory=list)
    started_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: Optional[str] = None
    attested_no_assistance: bool = False
    evaluation_version: int = 0
    allow_cloud_processing: bool = False
    dev_bypass: bool = False

class ScreeningStartRequest(BaseModel):
    profile_id: str
    attested_no_assistance: bool = False
    allow_cloud_processing: bool = False

class ScreeningAnswerSubmission(BaseModel):
    question_id: str
    answer: str
    elapsed_seconds: float = Field(ge=0, le=7200)
    keystrokes: int = Field(ge=0, le=100000)
    backspace_count: int = Field(ge=0, le=100000)
    paste_attempts: int = Field(ge=0, le=1000)
    focus_loss_count: int = Field(ge=0, le=1000)

class TrackedJobItem(BaseModel):
    job_id: str
    title: str
    company: str
    location: Optional[str] = "Remote"
    salary_range: Optional[str] = None
    readiness: Optional[str] = "Ready"
    url: Optional[str] = None
    tailored_resume_id: Optional[str] = None
    action_date: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class TailoredResumeItem(BaseModel):
    tailor_id: str
    job_id: str
    job_title: str
    job_company: str
    tailored_summary: str
    reordered_skills: List[str] = Field(default_factory=list)
    tailored_bullets: List[Dict[str, str]] = Field(default_factory=list)
    full_tailored_text: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class CandidateProfile(BaseModel):
    profile_id: str
    name: str = "Anonymous Candidate"
    email: Optional[str] = None
    phone: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    professional_summary: str = ""
    target_role: Optional[str] = None
    target_role_suggested: Optional[str] = None
    location_preference: Optional[str] = "Remote"
    experience_summary: str = ""
    total_years_experience: float = 0.0
    skills: List[SkillEvidence] = Field(default_factory=list)
    experiences: List[WorkExperience] = Field(default_factory=list)
    projects: List[ResumeProject] = Field(default_factory=list)
    education: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    additional_resume_sections: Dict[str, List[str]] = Field(default_factory=dict)
    parsing_warnings: List[str] = Field(default_factory=list)
    screening: Optional[ResumeScreening] = None
    saved_jobs: List[TrackedJobItem] = Field(default_factory=list)
    applied_jobs: List[TrackedJobItem] = Field(default_factory=list)
    tailored_resumes: List[TailoredResumeItem] = Field(default_factory=list)
    raw_resume_text: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class JobProfile(BaseModel):
    id: str
    title: str
    company: str
    location: str = "Remote"
    is_remote: bool = True
    description: str
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    salary_range: Optional[str] = None
    url: Optional[str] = None
    source: str = "Live API"  # RemoteOK, Arbeitnow, Adzuna, Manual
    posted_date: Optional[str] = None

class MatchedSkillDetail(BaseModel):
    skill: str
    tier: SkillTier
    evidence_str: str
    weight: float
    is_partial: bool = False
    related_to: Optional[str] = None

class MatchResult(BaseModel):
    job_id: str
    job: JobProfile
    match_score: float  # 0 to 100
    readiness: ReadinessLabel
    matched_skills: List[MatchedSkillDetail] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    partial_skills: List[MatchedSkillDetail] = Field(default_factory=list)
    explanation: str = ""
    score_breakdown: Dict[str, float] = Field(default_factory=dict)  # skill_fit, location_fit, trend_fit, growth_fit

class RoadmapResource(BaseModel):
    title: str
    url: str
    type: str  # "freeCodeCamp", "YouTube", "Docs", "Course"
    duration: str = "Self-paced"

class RoadmapSkill(BaseModel):
    skill_name: str
    current_tier: Optional[SkillTier] = None
    target_tier: SkillTier = SkillTier.PRACTICED
    priority: str = "High"  # Foundational gaps prioritized first
    why_needed: str
    resources: List[RoadmapResource] = Field(default_factory=list)

class RoadmapStage(BaseModel):
    stage_number: int
    title: str
    estimated_weeks: int
    focus_area: str
    skills: List[RoadmapSkill]
    milestone_project: str
    stage_narrative: str

class AdaptiveRoadmap(BaseModel):
    candidate_id: str
    target_role: str
    current_level: str
    overall_narrative: str
    stages: List[RoadmapStage]

class TechnicalQuestion(BaseModel):
    question: str
    skill_targeted: str
    candidate_tier: SkillTier
    difficulty: str  # Calibrated: "Advanced/Architectural" for Proven, "Foundational/Concepts" for Foundational
    sample_answer_guide: str

class StarQuestion(BaseModel):
    question: str
    resume_context: str  # Grounded in candidate's real bullet
    suggested_star_framework: Dict[str, str]

class CompanyFAQ(BaseModel):
    question: str
    answer: str
    source_type: str  # "Public Company Profile" or "JD-Derived (Job Description Only)"

class InterviewPrepKit(BaseModel):
    job_id: str
    job_title: str
    company: str
    readiness_label: ReadinessLabel
    technical_questions: List[TechnicalQuestion]
    star_questions: List[StarQuestion]
    readiness_checklist: List[str]
    company_faqs: List[CompanyFAQ]

class AnswerScoreRequest(BaseModel):
    profile_id: str
    question: str
    user_answer: str
    skill_targeted: Optional[str] = None
    difficulty: Optional[str] = None

class AnswerScoreResponse(BaseModel):
    score_value: int  # 1 to 10
    score_label: str  # "Needs Work", "Good", "Strong"
    feedback: str
    reframed_answer: str
    strengths: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)

class FairnessAuditReport(BaseModel):
    overall_status: str
    is_fair: bool
    summary: str
    proxy_checks: List[Dict[str, Any]]
    recommendations: List[str]
    details: Dict[str, Any]

class ResumeOptimizationReport(BaseModel):
    bullet_suggestions: List[Dict[str, str]]
    keyword_analysis: Dict[str, List[str]]
    radar_data: List[Dict[str, Any]]
    certifications: List[Dict[str, str]]

class RankingWeights(BaseModel):
    skill_fit: float = 0.50
    location_fit: float = 0.20
    market_trend: float = 0.15
    growth_potential: float = 0.15

class FeedbackLog(BaseModel):
    profile_id: str
    job_id: str
    thumbs_up: Optional[bool] = None
    applied: bool = False
    notes: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
