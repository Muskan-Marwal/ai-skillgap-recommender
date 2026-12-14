'use client'

import React, { useEffect, useRef, useState } from 'react'

type ScreeningState = { status: string; screening: any; current_index: number }

async function readApiResponse(res: Response) {
  const body = await res.text()
  let data: any
  try { data = body ? JSON.parse(body) : {} } catch {
    throw new Error(`Backend returned HTTP ${res.status} with a non-JSON response: ${body.slice(0, 180) || '(empty body)'}`)
  }
  if (!res.ok) throw new Error(data.detail || `Request failed with HTTP ${res.status}.`)
  return data
}

export function ScreeningTestView({ profile, onComplete }: { profile: any; onComplete: (profile: any) => void }) {
  const [state, setState] = useState<ScreeningState | null>(null)
  const [evaluator, setEvaluator] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [starting, setStarting] = useState(false)
  const [bypassing, setBypassing] = useState(false)
  const [attested, setAttested] = useState(false)
  const [cloudConsent, setCloudConsent] = useState(false)
  const [answer, setAnswer] = useState('')
  const [error, setError] = useState('')
  const [startedAt, setStartedAt] = useState(Date.now())
  const [keys, setKeys] = useState(0)
  const [backs, setBacks] = useState(0)
  const [blocked, setBlocked] = useState(0)
  const [focusLoss, setFocusLoss] = useState(0)
  const [submitting, setSubmitting] = useState(false)
  const [evaluation, setEvaluation] = useState<any>(null)
  const area = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    let live = true
    Promise.all([
      fetch(`/api/screening/${profile.profile_id}`).then(async res => { if (!res.ok) throw new Error('Could not load your screening session.'); return res.json() }),
      fetch('/api/screening/evaluator-status').then(async res => { if (!res.ok) throw new Error('Could not check AI evaluator status.'); return res.json() }),
    ]).then(([screeningData, evaluatorData]) => {
      if (live) { setState(screeningData); setEvaluator(evaluatorData) }
    }).catch(e => { if (live) setError(e.message) }).finally(() => { if (live) setLoading(false) })
    return () => { live = false }
  }, [profile.profile_id])

  useEffect(() => {
    setAnswer('')
    setStartedAt(Date.now())
    setKeys(0); setBacks(0); setBlocked(0); setFocusLoss(0)
    setEvaluation(null)
  }, [state?.current_index])

  useEffect(() => {
    const lost = () => { if (document.visibilityState === 'hidden') setFocusLoss(v => v + 1) }
    document.addEventListener('visibilitychange', lost)
    return () => document.removeEventListener('visibilitychange', lost)
  }, [])

  const start = async () => {
    setStarting(true); setError('')
    try {
      const res = await fetch('/api/screening/start', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ profile_id: profile.profile_id, attested_no_assistance: attested, allow_cloud_processing: cloudConsent }) })
      const data = await readApiResponse(res)
      setState(data)
    } catch (e: any) { setError(e.message) } finally { setStarting(false) }
  }

  const bypassForDevelopment = async () => {
    setBypassing(true); setError('')
    try {
      const res = await fetch(`/api/screening/${profile.profile_id}/dev-bypass`, { method: 'POST' })
      const data = await readApiResponse(res)
      setState(data)
      const profileRes = await fetch(`/api/profile/${profile.profile_id}`)
      if (profileRes.ok) onComplete(await profileRes.json())
    } catch (e: any) { setError(e.message) } finally { setBypassing(false) }
  }

  const submit = async () => {
    if (!current || answer.trim().length < 10) return
    setSubmitting(true); setError('')
    try {
      const res = await fetch(`/api/screening/${profile.profile_id}/answer`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question_id: current.question_id, answer, elapsed_seconds: (Date.now() - startedAt) / 1000, keystrokes: keys, backspace_count: backs, paste_attempts: blocked, focus_loss_count: focusLoss }) })
      const data = await readApiResponse(res)
      setEvaluation(data.evaluation)
      setState(data)
      if (data.status === 'completed') {
        const profileRes = await fetch(`/api/profile/${profile.profile_id}`)
        if (profileRes.ok) onComplete(await profileRes.json())
      }
    } catch (e: any) { setError(e.message) } finally { setSubmitting(false) }
  }

  if (loading) return <div className="rounded-2xl border border-slate-800 bg-slate-900 p-8 text-slate-300">Loading screening…</div>
  const screening = state?.screening
  const current = screening?.questions?.[state?.current_index || 0]
  const geminiReady = !!evaluator?.ready
  const canStart = geminiReady && cloudConsent

  return <section className="mx-auto max-w-3xl rounded-2xl border border-slate-800 bg-slate-900/95 p-6 sm:p-8 shadow-xl">
    <div className="mb-6 flex items-center justify-between gap-3">
      <div><p className="text-xs uppercase tracking-widest text-cyan-400">Resume Screening</p><h1 className="mt-1 text-2xl font-bold text-white">A conversation about your experience</h1></div>
      <span className="rounded-full border border-cyan-700 px-3 py-1 text-xs text-cyan-200">{screening?.dev_bypass ? 'Dev bypass' : screening?.status === 'completed' ? 'Screened' : 'Required'}</span>
    </div>
    <p className="mb-6 text-sm leading-6 text-slate-300">Answer each question in your own words without AI or outside help. Clipboard actions in the answer box are blocked. We save aggregate typing activity to help reviewers interpret the session; those signals cannot prove whether AI was used.</p>

    {evaluator && <div className={`mb-6 rounded-xl border p-4 text-sm ${canStart ? 'border-emerald-900 bg-emerald-950/30 text-emerald-200' : 'border-amber-800 bg-amber-950/30 text-amber-200'}`}>
      {geminiReady
        ? `Gemini API key and model check passed for: ${evaluator.models_available.join(' → ')}.`
        : evaluator.configured
          ? `Gemini is configured, but the connection or model check failed${evaluator.detail ? `: ${evaluator.detail}` : ''}. Screening cannot continue until it is available.`
          : `Gemini is not configured. Add GEMINI_API_KEY to backend/.env and configure one or more Gemini model IDs in GEMINI_MODELS.`}
    </div>}

    {evaluator?.dev_bypass_available && screening?.status !== 'completed' && <div className="mb-6 rounded-xl border border-amber-700 bg-amber-950/30 p-4 text-sm text-amber-100">
      <p><strong>Development shortcut:</strong> skip the interview to test the rest of the app. This does not evaluate answers or verify the candidate.</p>
      <button onClick={bypassForDevelopment} disabled={bypassing} className="mt-3 rounded-lg border border-amber-600 px-4 py-2 font-semibold text-amber-100 disabled:opacity-50">{bypassing ? 'Applying…' : 'Skip interview (development only)'}</button>
    </div>}

    {!screening && <div className="space-y-5">
      <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4 text-sm text-slate-300">
        <p className="font-semibold text-white">We parsed these resume details for your interview:</p>
        <dl className="mt-3 grid gap-2 sm:grid-cols-2">{[['Name', profile.name], ['Email', profile.email], ['Phone', profile.phone], ['GitHub', profile.github_url], ['LinkedIn', profile.linkedin_url], ['Summary', profile.professional_summary], ['Industry roles', profile.experiences?.map((x: any) => `${x.title} @ ${x.company}`).join('; ')], ['Projects (not industry roles)', profile.projects?.map((x: any) => x.title).join('; ')], ['Education', profile.education?.join('; ')], ['Skills', profile.skills?.map((x: any) => x.name).join(', ')], ['Certifications', profile.certifications?.join('; ')], ['Achievements', profile.achievements?.join('; ')]].filter(([, v]) => v).map(([k, v]) => <div key={String(k)}><dt className="text-slate-500">{k}</dt><dd className="break-words">{String(v)}</dd></div>)}</dl>
        {profile.parsing_warnings?.length > 0 && <p className="mt-3 text-amber-300">Parser notes: {profile.parsing_warnings.join(' ')}</p>}
      </div>
      <label className="flex gap-3 text-sm text-slate-300"><input type="checkbox" checked={attested} onChange={e => setAttested(e.target.checked)} className="mt-1 accent-cyan-500" />I confirm I will answer this screening without AI-generated answers or outside assistance.</label>
      <label className="flex gap-3 text-sm text-slate-300"><input type="checkbox" checked={cloudConsent} onChange={e => setCloudConsent(e.target.checked)} className="mt-1 accent-cyan-500" /><span>I consent to send my answer and relevant resume/job details to Google Gemini API for screening, job-fit explanations, and tailored resume drafts. Contact details are excluded from AI prompts. If this API project uses unpaid service, Google may use prompts and responses to improve its products, and human reviewers may process them; do not submit personal or sensitive data on that tier. <a className="text-cyan-300 underline" href="https://ai.google.dev/gemini-api/terms#unpaid-services" target="_blank" rel="noreferrer">Gemini API data terms</a>.</span></label>
      <button onClick={start} disabled={!attested || starting || !profile.raw_resume_text || !canStart} className="rounded-xl bg-cyan-600 px-5 py-3 font-semibold text-white disabled:opacity-40">{starting ? 'Starting…' : 'Start screening'}</button>
    </div>}

    {screening?.status === 'completed' && <div className={`rounded-xl border p-5 text-sm ${screening.dev_bypass ? 'border-amber-700 bg-amber-950/30 text-amber-100' : 'border-emerald-800 bg-emerald-950/30 text-emerald-100'}`}><p className="font-semibold">{screening.dev_bypass ? 'Development bypass active' : 'Resume screening completed'}</p><p className="mt-2 opacity-80">{screening.dev_bypass ? 'No answers were reviewed. This profile is not verified; the bypass only opens app features during local development.' : 'This status means the candidate completed the self-attested screening. It does not independently verify identity or the truth of resume claims.'}</p><p className="mt-3">{screening.dev_bypass ? 'Bypassed' : 'Completed'} {screening.completed_at ? new Date(screening.completed_at).toLocaleString() : ''}</p></div>}

    {screening?.status === 'in_progress' && current && <div>
      <div className="mb-3 flex justify-between text-xs text-slate-400"><span>Question {state!.current_index + 1} of {screening.questions.length}</span><span>{current.category}</span></div>
      <div className="mb-4 h-1.5 rounded-full bg-slate-800"><div className="h-1.5 rounded-full bg-cyan-500" style={{ width: `${((state!.current_index + 1) / screening.questions.length) * 100}%` }} /></div>
      {current.resume_item && <div className="mb-4 whitespace-pre-wrap rounded-xl border border-slate-800 bg-slate-950 p-4 text-sm text-slate-300"><span className="mb-1 block text-xs uppercase tracking-wider text-slate-500">From your resume</span>{current.resume_item}</div>}
      <h2 className="mb-4 text-lg font-semibold text-white">{current.prompt}</h2>
      <textarea ref={area} value={answer} spellCheck onChange={e => setAnswer(e.target.value)} onKeyDown={e => { if (e.key === 'Backspace' || e.key === 'Delete') setBacks(v => v + 1); if (e.key.length === 1 || e.key === 'Enter') setKeys(v => v + 1); if ((e.ctrlKey || e.metaKey) && ['v','c','x','a'].includes(e.key.toLowerCase()) || e.shiftKey && e.key === 'Insert') { e.preventDefault(); setBlocked(v => v + 1) } }} onPaste={e => { e.preventDefault(); setBlocked(v => v + 1) }} onCopy={e => { e.preventDefault(); setBlocked(v => v + 1) }} onCut={e => { e.preventDefault(); setBlocked(v => v + 1) }} onContextMenu={e => e.preventDefault()} rows={7} placeholder="Type your answer here…" className="w-full resize-y rounded-xl border border-slate-700 bg-slate-950 p-4 text-sm leading-6 text-slate-100 outline-none focus:border-cyan-500" />
      <div className="mt-2 text-xs text-slate-500">{answer.trim().length} characters · Clipboard actions are disabled in this field.</div>
      {evaluation && <div className={`mt-4 rounded-xl border p-4 text-sm ${evaluation.accepted ? 'border-emerald-800 bg-emerald-950/30 text-emerald-100' : 'border-rose-800 bg-rose-950/30 text-rose-100'}`}>
        <p className="font-semibold">{evaluation.accepted ? 'Answer accepted' : 'Answer needs revision'} · AI review score {evaluation.score}/100</p>
        <p className="mt-1">{evaluation.summary}</p>
        <p className="mt-2 text-xs opacity-80">Relevance {evaluation.review_dimensions?.relevance}/5 · Coherence {evaluation.review_dimensions?.coherence}/5 · Resume alignment {evaluation.review_dimensions?.factual_alignment}/5 · Evidence {evaluation.review_dimensions?.evidence}/5 · Authenticity consistency {evaluation.review_dimensions?.authenticity}/5</p>
        {evaluation.authenticity_concerns?.length > 0 && <p className="mt-2 text-xs">Reviewer flags: {evaluation.authenticity_concerns.join(' · ')}</p>}
        {!evaluation.accepted && <p className="mt-2">{evaluation.revision_guidance}</p>}
        <p className="mt-2 text-xs opacity-70">This is an AI quality and consistency review, not proof that AI was or was not used.</p>
      </div>}
      {error && <p className="mt-3 text-sm text-rose-300">{error}</p>}
      <button onClick={submit} disabled={submitting || answer.trim().length < 10} className="mt-5 rounded-xl bg-cyan-600 px-5 py-3 font-semibold text-white disabled:opacity-40">{submitting ? 'Saving…' : state!.current_index + 1 === screening.questions.length ? 'Finish screening' : 'Save answer and continue'}</button>
    </div>}
    {error && !current && <p className="mt-4 text-sm text-rose-300">{error}</p>}
  </section>
}
