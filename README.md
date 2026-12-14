# AI Skill-Gap Analyzer & Job Recommender

> An autonomous, evidence-grounded career intelligence platform and live scoped job recommender built with FastAPI, Next.js, ESCO taxonomy graph, Fairlearn, and sentence embeddings.

---

## 🌟 Overview & Core Value Proposition

Most job portals either match candidates on trivial keyword presence or flood users with hundreds of irrelevant postings. **AI Skill-Gap Analyzer** introduces an **evidence-weighted paradigm**:

1. **Upload Once**: Candidate uploads their resume (PDF/DOCX) or pastes text.
2. **Evidence-Based Proficiency Tiers**: Instead of binary skill presence, the system parses work histories and date ranges to classify each skill into:
   - 🟢 **Proven**: $\ge 3.0$ years of demonstrated use across $\ge 2$ roles/projects with high recency.
   - 🟡 **Practiced**: $1.0 - 2.9$ years of applied experience.
   - ⚪ **Foundational**: $< 1.0$ year, or listed only in skills inventory without career track record.
3. **Role-Scoped Live Job Ingestion**: Infers candidate's target role or takes user input, then pulls live postings from **RemoteOK**, **Arbeitnow**, and **Adzuna** scoped strictly to that role (capping working pool to 50-100 relevant postings).
4. **Weighted Semantic Matching & Readiness Engine**: Computes match scores and assigns clear readiness ratings:
   - 🟢 **Ready** ($\ge 80\%$ required skills matched at Practiced/Proven tier)
   - 🟡 **Developing** ($50\% - 79\%$)
   - 🔴 **Skill Gap** ($< 50\%$)
5. **Explainable Skill-Gap Deep Dive**: Explains matches with zero hallucinations, grounded strictly in candidate evidence strings and JD requirements.
6. **Adaptive 3-Stage Career Roadmap**: Prerequisite-sequenced progression with direct links to free courses (**freeCodeCamp**, **YouTube**, **MDN**).
7. **Interview Prep Kit**: Technical questions calibrated harder for candidate's Proven skills, STAR behavioral scenarios from real resume bullets, and JD/Company FAQs.
8. **Fairlearn Fairness Self-Audit**: Validates demographic parity across name/cultural origin, education pedigree, and geographic proxies.
9. **ATS Resume Rewrite Suite & Skill Radar**: Google XYZ formula bullet suggestions and 6-dimensional skill coverage chart.
10. **Multi-Objective Re-ranking**: Live interactive sliders for Skill Fit, Location/Remote, Market Trend, and Growth Potential.

---

## 🛠️ Architecture & Tech Stack

- **Backend**: Python 3.12+ (Python 3.14 verified), FastAPI, Uvicorn, SQLite (`ai_skillgap.db`), Pydantic v2.
- **Taxonomy & Graph**: Curated ESCO Skill Graph with NetworkX graph distance and synonym normalization.
- **Embeddings & NLP**: optional `sentence-transformers` (`all-MiniLM-L6-v2`) with TF-IDF fallback, `pdfplumber`, and `python-docx`.
- **Fairness & Governance**: `fairlearn` (demographic parity difference, selection rate ratio).
- **Frontend**: Next.js 15 (App Router), TypeScript, Tailwind CSS, Recharts, Lucide Icons.
- **LLM Grounding**: Google Gemini API for screening, grounded job-fit explanations, and tailored resume drafts. Prompts are grounded in supplied candidate/job facts, with checks against invented numeric claims and deterministic fallbacks when cloud AI is not allowed or unavailable. AI drafts still need human review.

---

## 🚀 How to Run Locally

### 1. Start the Backend API (FastAPI)
```powershell
# Install uv once if it is not already available
py -3.14 -m pip install --user uv

cd backend

# Copy the example config and add your Gemini API key.
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env

uv sync --locked
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API Documentation will be live at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

The backend reads `backend/.env`. Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey) and place it in `GEMINI_API_KEY`. The example config uses `gemini-3.8-flash` with `gemini-3.5-flash-lite` as a fallback; model access, quotas, and pricing depend on the current AI Studio project and can change. Check `http://127.0.0.1:8000/api/screening/evaluator-status` to confirm the key and model IDs are available. Candidates must consent before cloud screening; that consent also enables cloud job-fit explanations and tailored resume drafts. Contact details are excluded from AI prompts. Screening prompts include only question-relevant resume evidence; tailoring uses structured experience and job facts. AI scores assess answer quality and consistency; they cannot prove whether a person used AI to write an answer.

For local development only, set `APP_ENV=development` and `ENABLE_SCREENING_DEV_BYPASS=true` in `backend/.env`. The screening page then offers a **Skip interview (development only)** button so you can test the rest of the app. Bypassed profiles are marked **Dev bypass · not screened**, and are not treated as screened when the flag is disabled. Keep the bypass disabled in deployment by setting `APP_ENV=production` and `ENABLE_SCREENING_DEV_BYPASS=false`.

### 2. Start the Frontend (Next.js)
```powershell
# In another terminal:
cd frontend
npm ci
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.

---

Run `uv sync --locked` from `backend` to recreate the backend environment exactly from `uv.lock`. Run `npm ci` from `frontend` to recreate the frontend dependencies exactly from `package-lock.json`.

## 🧪 Automated Test Suite

Run the full automated test suite covering all tasks T1 through T13:
```bash
pytest backend/tests/test_all_tasks.py -v
```

---

## 🌐 Production Deployment Guide (Free Tiers)

### Deploy Backend to Render (Free Tier)
1. Fork or push this repository to GitHub.
2. Sign in to [Render.com](https://render.com) and click **New + Web Service**.
3. Connect your GitHub repository.
4. Set the following configuration:
   - **Root Directory**: `backend`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install uv && uv sync --locked --no-dev`
   - **Start Command**: `uv run --no-sync uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Click **Create Web Service**. Your API URL will be: `https://<your-app>.onrender.com`.

### Deploy Frontend to Vercel (Free Tier)
1. Sign in to [Vercel.com](https://vercel.com) and click **Add New Project**.
2. Select your repository.
3. Configure the project:
   - **Framework Preset**: Next.js
   - **Root Directory**: `frontend`
   - **Environment Variables**:
     - `NEXT_PUBLIC_API_URL` = `https://<your-app>.onrender.com`
4. Click **Deploy**. Vercel will build and assign a global CDN URL (e.g. `https://your-skillgap.vercel.app`).

---

## 🔍 Verification Checklist ("What Working Looks Like")

1. **Resume Upload**: Uploading a PDF resume displays candidate name, years of experience, and extracts evidence-weighted badges (e.g. `Proven — 3.5 yrs @ Acme, used in 2 roles`).
2. **Role Targeting**: Inferred role suggestion appears (e.g. "Senior Backend Engineer") with one-click scoped search.
3. **Live Matches**: Scoped postings appear with colored readiness pills (**Ready**, **Developing**, **Skill Gap**), fit scores, and matched skill tags.
4. **Explain Gap**: Clicking "Explain Skill Gap" opens a modal breaking down exact years of evidence vs job gaps.
5. **Career Roadmap**: Clicking the "Career Roadmap" tab renders a 3-stage visual path with direct freeCodeCamp/YouTube links.
6. **Interview Simulator**: Generates calibrated technical questions and STAR questions grounded in your resume.
7. **Fairness Audit**: Shows Fairlearn demographic parity report with $0.00$ proxy disparity across name and university slices.
8. **Ranking Sliders**: Moving the sliders immediately re-sorts the job match list in real time.
