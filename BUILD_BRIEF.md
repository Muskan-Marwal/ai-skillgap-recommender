\# BUILD\_BRIEF.md — AI Skill-Gap Analyzer \& Job Recommender



\## READ THIS FIRST, ALWAYS

This file is the permanent source of truth for this project — not the chat history, which can be lost (crash, power cut, closed session). At the start of EVERY session, read this file in full, then read PROGRESS.md, before writing or changing anything.



\## SESSION RESUME PROTOCOL (run this every time you reconnect to this project)

1\. List the files/folders in this repo.

2\. If PROGRESS.md exists, read it fully — task status AND the Decisions Log (see below) — and summarize the current state back to the builder in plain English.

3\. If PROGRESS.md doesn't exist yet, this is a fresh start — proceed to T1.

4\. Do NOT delete, overwrite, or restart anything already marked complete in PROGRESS.md.

5\. Report your understanding of the current state and wait for the builder to confirm it's correct before continuing or starting the next task.



\---



ROLE: Autonomous full-stack builder. Build ALL tasks below in sequence. Do not stop for confirmation between tasks — only stop for a genuinely blocking decision, or per the Resume Protocol above after a reconnect.



PROJECT: AI skill-gap analyzer + job recommender. Core flow: candidate uploads a resume ONCE → system either uses a role the candidate types in, or infers a likely target role from the resume itself → pulls a scoped, relevant set of live postings for that role (NOT the entire job market) → matches against that shortlist with a score + readiness label per job, explains why using evidence-weighted skill levels, generates a long-term roadmap, preps for interviews, self-audits for fairness, and remembers the candidate across visits via a stored profile. Pasting a single JD manually stays as a secondary, optional path.



BUILDER: Non-technical. All chat replies to them = short (3-5 lines): what was built, how to run it, what "working" looks like. Full technical detail goes in README.md/PROGRESS.md, not chat.



\### STACK (fixed, free/open-source only)

Backend: Python + FastAPI. Frontend: Next.js + TS + Tailwind.

Embeddings: sentence-transformers (all-MiniLM-L6-v2), local.

Vector store: ChromaDB, local file-based.

LLM: Ollama local (llama3.1/mistral) default; Groq free-tier API as swappable alt via config.

Taxonomy: ESCO (cache dataset locally on first run).

Parsing: pdfplumber, python-docx, spaCy.

Fairness: Fairlearn.

Job data: Adzuna, RemoteOK, Arbeitnow (free tiers, no-auth where possible).

DB: SQLite default (zero setup); Postgres optional via env var. Holds CandidateProfile, match history, job cache.

Auth: no external OAuth needed — a simple local profile ID (name + generated key, stored in browser) is enough for personalization; don't over-engineer this.

Runtime: local terminal only (whatever IDE/agent is currently in use — Antigravity, Cursor, Kilo Code, etc. This brief is tool-agnostic on purpose).



\### DESIGN DIRECTIVE (applies to every UI task)

Modern, minimal, card-based layout. Real color palette + type scale as reusable design tokens, not default gray Tailwind. Generous whitespace, consistent spacing scale, subtle motion on state changes. Light/dark mode. Data-heavy views (match list, roadmap, radar chart) should read at a glance.



\### AUTONOMY RULES (token/quota discipline + crash resilience)

\- Write code directly to files. Never paste full file contents into chat.

\- Touch only files relevant to the current task — no full-repo re-scans.

\- On repeated failure: retry max 2x on the same error, then log under "Known Issues" in PROGRESS.md and move on.

\- After EVERY task — no exceptions, including partial/interrupted ones — update PROGRESS.md with:

&#x20; 1. Task #, status (done/partial/blocked).

&#x20; 2. Exact run/test command.

&#x20; 3. Known issues.

&#x20; 4. \*\*Decisions Log entry\*\*: any default chosen for an ambiguous point, any naming/threshold/schema decision made (e.g. "readiness threshold = 80%", "skill tiers named Foundational/Practiced/Proven"). This is what lets a different session, tool, or model resume correctly without contradicting earlier choices — write it every time, not just at major milestones.

\- Ambiguous/non-critical gap → pick the sensible default, note it in the Decisions Log, keep going. Hard-stop only for a required API key with no free workaround, or a destructive action.

\- Never cut a feature to save tokens. Use what you need for correctness/completeness; brevity applies to chat replies and repo-scanning only.



\### BUILD ORDER



\*\*T1 — Resume Parsing + Skill Graph + Evidence-Based Skill Levels\*\*

repo structure (backend/, frontend/, README.md) · parse uploaded resume (PDF/DOCX) → canonical JSON, normalize skills via ESCO · build skill-relationship graph from ESCO · for EACH extracted skill, derive a proficiency tier from real evidence: work-history date ranges (years of use), count of distinct roles/projects mentioning it, recency (most recent role weighted higher) → tier as Foundational / Practiced / Proven, with a short evidence string attached (e.g. "Proven — 3 yrs @ Acme, used in 2 projects"). Reused by every module below — never re-derive it downstream.



\*\*T2 — Candidate Profile Storage\*\*

persist a CandidateProfile per user: skills+tiers+evidence, experience summary, education, location preference, target role (see T4) → simple local profile ID for returning visits, no external auth.



\*\*T3 — Scoped Live Job Ingestion\*\*

pull postings from Adzuna/RemoteOK/Arbeitnow, normalize to the same canonical JobProfile schema as T1 → query using a role/keyword filter (see T4), not an unbounded pull — cap pool size (e.g. top 50-100 relevant), refreshed periodically.



\*\*T4 — Role Targeting\*\*

UI: optional text field — "What role are you looking for?" If blank, infer a likely target role from the resume (most recent title + dominant skill cluster) and show it back as an editable suggestion before proceeding. Saved to CandidateProfile.



\*\*T5 — Matching + Readiness Engine\*\*

embed resume, match against T3's scoped shortlist for the target role → ranked results with score + readiness label: "Ready" (≥80% required skills matched at Practiced/Proven tier, only minor gaps), "Developing" (50-79%), "Skill Gap" (<50%) — tier-weighted. Secondary optional path: paste a single JD manually → same engine, one-off, clearly a separate entry point, never the default.



\*\*T6 — Explainable Skill-Gap\*\*

per matched job: matched/missing/partial skills via the skill graph, each matched skill annotated with tier + evidence from T1 → LLM explanation grounded only in that structured data — no invented skills or fabricated experience.



\*\*T7 — Match History\*\*

persist every match run (scores, readiness, timestamp) against CandidateProfile → dashboard to revisit past sessions, see readiness trend over time.



\*\*T8 — Long-Term Adaptive Career Roadmap\*\*

using full skill-evidence picture across top matches, build prerequisite-sequenced, multi-stage roadmap (current role → next tier → tier after), prioritizing Foundational-tier skills first → free learning resources per skill + LLM narrative connecting stages.



\*\*T9 — Interview Prep w/ JD + Company FAQs\*\*

auto-offer when a job is "Ready" (also manual trigger) → generate, grounded only in real data: (1) technical Q-bank from JD's required skills, calibrated harder for Proven-tier skills, lighter for Foundational, (2) STAR behavioral Qs tailored to candidate's actual resume bullets/projects, (3) readiness checklist from remaining partial\_skills, (4) FAQ combining JD specifics with best-effort public company info via free no-auth lookup — if unavailable, JD-only and labeled as such, never fabricate company facts.



\*\*T10 — Fairness Audit\*\*

Fairlearn checks on recommendation outputs for proxy bias (name patterns, school names, location) without protected attributes as inputs → plain-language report page.



\*\*T11 — Resume Enhancement Suite\*\*

(a) resume rewrite assistant — ATS-friendly bullet suggestions using matched keywords, (b) skill-gap radar/visual chart — matched vs missing coverage per job, tier-colored, (c) certification recommender — maps missing/Foundational-tier skills to free certifications.



\*\*T12 — Multi-Objective Ranking + Final Polish\*\*

adjustable weight sliders (skill fit / location / market trend / growth) with live re-rank · full UI pass against DESIGN DIRECTIVE · error handling + loading states · deploy prep for free hosting (Render/Railway backend, Vercel frontend) with numbered, plain-English deploy steps in README.md.



\*\*T13 — Feedback Logging (OPTIONAL, build LAST, only if quota remains)\*\*

👍/👎 + "applied" checkbox per recommendation, logged with timestamps · offline eval script computing Precision@K. Skip entirely if quota is tight — nothing else depends on this.



\### END-OF-TASK CHAT REPLY FORMAT

1\. What was built (1-2 lines).

2\. Exact command(s) to run it.

3\. What "working" looks like, so a non-technical person can self-verify.

4\. Confirm PROGRESS.md (including Decisions Log) was updated.

