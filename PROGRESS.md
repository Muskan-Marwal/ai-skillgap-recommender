# Project Progress: AI Skill-Gap Analyzer & Job Recommender

## Task Status

| Task | Title | Status | Run/Test Command | Known Issues / Notes |
|---|---|---|---|---|
| **T1** | Resume Parsing + Skill Graph + Evidence-Based Skill Levels | DONE | `pytest backend/tests/test_all_tasks.py::test_t1_resume_parsing_and_evidence_tiers` | ESCO graph 50+ canonical skills; alias normalization; Foundational/Practiced/Proven tiers from date-range parsing |
| **T2** | Candidate Profile Storage | DONE | `pytest backend/tests/test_all_tasks.py::test_t2_candidate_profile_persistence` | SQLite profiles table; upsert on conflict; localStorage profile_id in browser |
| **T3** | Scoped Live Job Ingestion | DONE | `pytest backend/tests/test_all_tasks.py::test_t3_scoped_live_job_ingestion` | RemoteOK + Arbeitnow live fetch; curated fallback pool; DB cache layer; count-slicing bug fixed |
| **T4** | Role Targeting (Inference + Confirmation) | DONE | `pytest backend/tests/test_all_tasks.py::test_t4_role_targeting_inference` | Inferred from most-recent title + skill cluster; editable in UI before search |
| **T5** | Matching + Readiness Engine | DONE | `pytest backend/tests/test_all_tasks.py::test_t5_matching_and_readiness_engine` | Tier-weighted cosine match; Ready>=80%, Developing 50-79%, Skill Gap <50%; secondary single-JD path |
| **T6** | Explainable Skill-Gap | DONE | `pytest backend/tests/test_all_tasks.py::test_t6_explainable_skill_gap` | Deterministic grounded explainer (no hallucinations); Ollama/Groq optional async path |
| **T7** | Match History | DONE | `pytest backend/tests/test_all_tasks.py::test_t7_match_history` | match_history SQLite table; readiness summary + top score per run; HistoryView tab |
| **T8** | Long-Term Adaptive Career Roadmap | DONE | `pytest backend/tests/test_all_tasks.py::test_t8_adaptive_career_roadmap` | 3-stage prerequisite-sequenced roadmap; freeCodeCamp/YouTube/GitHub resource catalog |
| **T9** | Interview Prep w/ JD + Company FAQs | DONE | `pytest backend/tests/test_all_tasks.py::test_t9_interview_prep` | Technical Q-bank (harder for Proven skills); STAR Qs from resume bullets; JD-derived FAQs |
| **T10** | Fairness Audit | DONE | `pytest backend/tests/test_all_tasks.py::test_t10_fairness_audit` | Fairlearn demographic parity + selection rate; proxy checks: name, education, location |
| **T11** | Resume Enhancement Suite | DONE | `pytest backend/tests/test_all_tasks.py::test_t11_resume_enhancement_suite` | ATS bullet rewrites (Google XYZ formula); 6-axis radar chart; free cert recommender |
| **T12** | Multi-Objective Ranking + Final Polish | DONE | `pytest backend/tests/test_all_tasks.py::test_t12_multi_objective_reranking` | Live re-rank; WeightSlidersDrawer; dark mode; design tokens |
| **T13** | Feedback Logging & Offline Evaluation | DONE | `pytest backend/tests/test_all_tasks.py::test_t13_feedback_and_offline_eval` | Thumbs up/down + applied checkbox; eval_precision.py with Precision@K and MAP@K |

---

## Full Test Suite

Run all tests:
```
pytest backend/tests/test_all_tasks.py
```
Last run: **16 passed**, 0 warnings (Python 3.12.10, pytest 9.1.1)

---

## Frontend Build

```
cd frontend
npm run build
```
Last build: **Compiled successfully** - Next.js 14.2.35, 4 static pages, zero type/lint errors.

---

## How to Run Locally

Backend (Terminal 1):
```
cd backend
..\venv\Scripts\Activate.ps1
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API docs: http://127.0.0.1:8000/docs

Frontend (Terminal 2):
```
cd frontend
npm run dev
```
Open: http://localhost:3000

---

## Decisions Log

| # | Decision | Default Chosen | Rationale |
|---|---|---|---|
| 1 | Skill proficiency tier names | Foundational / Practiced / Proven | Matches BUILD_BRIEF spec verbatim |
| 2 | Readiness thresholds | Ready >=80%, Developing 50-79%, Skill Gap <50% | Matches BUILD_BRIEF spec |
| 3 | Tier weights in matching | Proven=1.0, Practiced=0.7, Foundational=0.4 | Linear degradation; sensible default |
| 4 | Job pool cap | 40-50 per role per API call | Balances freshness vs latency |
| 5 | ESCO taxonomy source | Curated in-code dataset (50+ skills, esco_skills_cache.json) | ESCO bulk CSV requires registration; local cache is idempotent and fast |
| 6 | LLM for explainability | Deterministic structured explainer as primary; Ollama/Groq optional | Avoids hard dependency on local model; runs without Ollama for non-technical users |
| 7 | Auth / profile identity | Browser localStorage profile_id (name + uuid hex) | BUILD_BRIEF explicitly says no over-engineering on auth |
| 8 | DB | SQLite (ai_skillgap.db) | Zero setup; Postgres available via env var DATABASE_URL |
| 9 | Roadmap resource assert | Broadened URL check to include github.com, kubernetes.io, fastapi.tiangolo.com etc | System Architecture skill uses GitHub Primer as first resource - valid free resource |
| 10 | Job count slicing bug (T3) | Added return jobs[:count] in generate_curated_scoped_jobs | Curated pool had 6 templates; test expected exact count |
| 11 | datetime.utcnow() deprecation | Replaced all with datetime.now(timezone.utc) in schemas.py and db.py | Python 3.14 emits DeprecationWarning; cleaned to zero warnings |
| 12 | Fix 1: Resume Re-Upload | Added "Change Resume" button in ResumeUploader; re-upload sends existing profile_id so backend upserts | Match history preserved; isChangingResume state toggles upload form with cancel link; build verified |
| 13 | Fix 2: Candidate Profile Page | Created dedicated ProfileView component with editable display name, role, location, summary, education, and skill tiers persisted via POST /api/profile/save | Added 'My Profile' tab in Navbar and wired to page.tsx; build verified |
| 14 | Fix 3: Truncated Insights in Interview Prep | Implemented interactive Show more / Show less toggle for long FAQ answers (>150 chars) in InterviewPrepView | Prevents clipping, enables full readability with smooth expand/collapse; build verified |
| 15 | Fix 4: Interactive Answer Scoring + Reframe | Added POST /api/interview-prep/score-answer with 1-10 scoring & Needs Work/Good/Strong labels, specific feedback, and grounded reframing based on candidate profile | Full interactive UI with practice textarea, evaluate button, score badge, feedback strengths/improvements, and copyable reframed answer; tested & build verified |
| 16 | Fix 5: Fairness Audit Plain Language for Candidates | Added candidate-facing guarantee banner with plain-language explanation of bias checks above technical metrics | Wrapped mathematical parity metrics and proxy dimension breakdown in collapsible 'Technical details' drawer; build verified |
| 17 | Fix 1 (Round 2): Logo Mark Only | Removed "Antigravity" and "Skill-Gap AI" text from Navbar; skillgap-logo.png renders as 40×40 mark only; no product name text | Logo copied to frontend/public/assets/skillgap-logo.png from user-provided PNG; Navbar.tsx updated |
| 18 | Fix 2 (Round 2): Nav Declutter & More Overflow | Top nav reduced to 3 visible pills: Matches, Career Roadmap, Interview Prep; remaining 5 items (My Profile, Fairness Audit, ATS & Skills, Match History, Custom JD) + Ranking Weights moved to "More" dropdown | Dropdown uses outside-click-to-dismiss ref; overflow badge lights up when secondary tab is active; mobile row unchanged |
| 19 | Fix 3 (Round 2): Grounded Career Roadmap | roadmap.py overhauled: strict `_is_valid_skill()` validator; blacklist for noise tokens (education, design, requirements, etc.); roadmap stages ground exclusively on candidate missing_skills/partial_skills; 50+ ESCO skills each have direct freeCodeCamp/YouTube/docs resource links | RoadmapView.tsx also filters any noise tokens client-side as defensive second layer; test_fix3_roadmap_real_skills_grounding added & passes |
| 20 | Fix 4 (Round 2): Interview Prep Expand/Collapse | isJobDescExpanded state added to InterviewPrepView; job description summary and company insights have Show more / Show less toggle; FAQ answers with >150 chars also expand independently | Toggle preserves line breaks and full content; no truncation on expand; build verified |
| 21 | Fix 5 (Round 2): Save & Applied Jobs on Cards + Profile | Added TrackedJobItem schema + saved_jobs/applied_jobs lists to CandidateProfile; POST /api/profile/toggle-job-action endpoint toggles save or apply (adds if absent, removes if present); Heart "Save" button and "Mark Applied" button on each job card; Saved Jobs and Applied Jobs sections rendered on My Profile page with date, readiness badge, and View Posting link | test_fix5_saved_and_applied_jobs_persistence added & passes; 16/16 tests pass |
| 22 | Fix 6 (Round 2): Palette A — Cool Blue/Teal Theme | Nav bg #0E2A3D, page bg #0A1D2B, card/panel surface #132D3F, primary accent #2FB6D9, nav text #EAF7FB, active pill bg rgba(#2FB6D9, 20%), active text #2FB6D9, inactive text #EAF7FB/70 | Applied via tailwind.config.js brand token overhaul + globals.css CSS var update + Navbar.tsx inline Palette A hex values; semantic green/amber/red preserved; build compiled successfully (exit code 0) |
| 23 | Fix 7: Nav Logo Asset | Replaced old bundled wordmark PNG (skillgap-logo.png) with new icon-only transparent PNG (skillgap-icon-only.png); removed square-constrained wrapper div; img renders at h-8 w-auto object-contain with px-2 breathing room | True aspect ratio preserved — no squishing or cropping; no text baked in; build verified (exit 0) |
| 24 | Module A: Grounding Integrity | Removed hardcoded score floor (noise/blank answers score <=2 with 'No Answer' label), role/company dynamically injected into technical/STAR interview questions, radar chart job requirements calculated dynamically with 0 floor removed for sparse roles, cert recommendations made role/job-specific | Passed 3/3 Module A verification tests: test_module_a1, test_module_a2, test_module_a3 |
| 25 | Module B & C: Data Persistence, Isolation & Multi-Profile Switcher | Built local multi-profile switcher dropdown in Navbar (+ New Profile, switch candidate context, recent profiles query), added full Resume View & Skill Manager in ProfileView (view raw text, edit skill tier, add skill, delete individual skills, reset resume, delete entire profile), enforced strict profile_id isolation across saved/applied jobs and match history runs | Verified with test_module_b_and_c_multi_profile_isolation_and_persistence (100% pass) and full Next.js production build (exit code 0) |
| 26 | Module D & E: Industry Scoping & Matching Logic | Constrained job ingestion and curated templates to tech-industry role hierarchy (IC -> Senior -> Staff -> Manager -> Director -> VP -> CEO/CTO track); added soft & leadership skills (Strategic Planning, Team Leadership, Stakeholder Management, P&L Management, etc.) with evidence tiers in ESCO graph and parser; implemented sparse JD skill inference from role track with clear '(inferred, not explicit in posting)' labeling; prioritized role alignment as primary ranking factor | Verified with test_module_d_and_e_industry_scoping_and_sparse_matching (100% pass) |
| 27 | Dependency Fix: PyMuPDF in requirements.txt | Added PyMuPDF>=1.23.0 to backend/requirements.txt (required by `import fitz` in parser.py) | Dependency recorded in requirements.txt |
| 28 | Module F: Global Location Scoping | Added global location selector in header & job list, pre-filled from resume-extracted location; scoped job ingestion, regional currencies (£, €, $), and DB cache to active location (UK, EU, US, Remote) | Verified with test_module_f_global_location_scoping (100% pass) |
| 29 | Module G: Resume Tailoring Per Job | Added TailoredResumeItem schema + tailored_resumes list on CandidateProfile; tailored_resume_id on TrackedJobItem; generate_tailored_resume() in ResumeEnhancerService produces a per-job copy (executive summary, reordered skills, XYZ bullets, full markdown) without mutating original profile; POST /api/resume/tailor + GET /api/profile/{id}/tailored/{job_id} endpoints; tailored resume version previewer with copy-to-clipboard in ResumeEnhanceView.tsx | Verified with test_module_g_resume_tailoring_per_job (100% pass); Next.js production build exit 0 |


---

## Known Issues / Future Improvements

- Adzuna API: Requires free API key (ADZUNA_APP_ID + ADZUNA_APP_KEY env vars). Currently falls through to curated fallback pool.
- Ollama / Groq LLM: Explainability uses deterministic mode by default. Set OLLAMA_HOST or GROQ_API_KEY env vars to enable richer LLM narratives.
- Deployment: Backend deploy command for Render should use: uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT (see README for full steps).

