'use client'

import React, { useState, useEffect } from 'react'
import { 
  Mic, 
  Sparkles, 
  HelpCircle, 
  CheckSquare, 
  Building2, 
  ShieldCheck, 
  ChevronDown, 
  ChevronUp, 
  Award,
  Layers,
  Send,
  CheckCircle2,
  AlertCircle,
  Copy,
  Check
} from 'lucide-react'

interface InterviewPrepViewProps {
  profile: any
  selectedJob: any
  matches: any[]
}

export const InterviewPrepView: React.FC<InterviewPrepViewProps> = ({
  profile,
  selectedJob,
  matches
}) => {
  const [activeJob, setActiveJob] = useState<any>(selectedJob || (matches && matches[0]?.job))
  const [prepKit, setPrepKit] = useState<any>(null)
  const [isLoading, setIsLoading] = useState<boolean>(false)
  const [openStarIdx, setOpenStarIdx] = useState<number | null>(0)
  const [expandedFaqs, setExpandedFaqs] = useState<Record<number, boolean>>({})
  const [isJobDescExpanded, setIsJobDescExpanded] = useState<boolean>(false)

  // Fix 4: Interactive Answer Scoring State
  const [userAnswers, setUserAnswers] = useState<Record<string, string>>({})
  const [scoringResults, setScoringResults] = useState<Record<string, any>>({})
  const [isScoring, setIsScoring] = useState<Record<string, boolean>>({})
  const [copiedKey, setCopiedKey] = useState<string | null>(null)

  const toggleFaq = (idx: number) => {
    setExpandedFaqs((prev) => ({ ...prev, [idx]: !prev[idx] }))
  }

  const handleScoreAnswer = async (key: string, question: string, skill?: string, difficulty?: string) => {
    const answer = (userAnswers[key] || '').trim()
    if (!answer || !profile?.profile_id) return

    setIsScoring((prev) => ({ ...prev, [key]: true }))
    try {
      const res = await fetch('/api/interview-prep/score-answer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: profile.profile_id,
          question: question,
          user_answer: answer,
          skill_targeted: skill,
          difficulty: difficulty
        })
      })
      if (res.ok) {
        const data = await res.json()
        setScoringResults((prev) => ({ ...prev, [key]: data }))
      }
    } catch (e) {
      console.error(e)
    } finally {
      setIsScoring((prev) => ({ ...prev, [key]: false }))
    }
  }

  const handleCopy = (key: string, text: string) => {
    navigator.clipboard.writeText(text)
    setCopiedKey(key)
    setTimeout(() => setCopiedKey(null), 2500)
  }

  useEffect(() => {
    if (selectedJob) {
      setActiveJob(selectedJob)
    } else if (matches && matches.length > 0 && !activeJob) {
      setActiveJob(matches[0].job)
    }
  }, [selectedJob, matches])

  useEffect(() => {
    if (profile?.profile_id && activeJob?.id) {
      loadInterviewPrep()
    }
  }, [profile?.profile_id, activeJob?.id])

  const loadInterviewPrep = async () => {
    if (!profile?.profile_id || !activeJob?.id) return
    setIsLoading(true)
    try {
      const res = await fetch('/api/interview-prep/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: profile.profile_id,
          job_id: activeJob.id
        })
      })
      if (res.ok) {
        const data = await res.json()
        setPrepKit(data)
      }
    } catch (e) {
      console.error(e)
    } finally {
      setIsLoading(false)
    }
  }

  if (!profile) {
    return (
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-10 text-center space-y-3">
        <Mic className="h-8 w-8 text-slate-500 mx-auto" />
        <h3 className="text-base font-semibold text-slate-200">No Profile Selected</h3>
        <p className="text-sm text-slate-400">Upload a resume to generate tailored technical & behavioral interview prep.</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header & Job Selector */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 sm:p-7 shadow-xl space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 text-xs font-semibold uppercase tracking-wider mb-2">
              <Mic className="h-3.5 w-3.5" />
              <span>Evidence-Calibrated Interview Preparation</span>
            </div>
            <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
              Interview Simulator & FAQ Kit
            </h2>
            <p className="text-xs text-slate-400">
              Calibrated technical challenges for your Proven skills + STAR stories grounded in your actual resume bullets.
            </p>
          </div>

          {/* Job Selector Dropdown */}
          {matches && matches.length > 0 && (
            <div className="min-w-[260px]">
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Target Opportunity</label>
              <select
                value={activeJob?.id}
                onChange={(e) => {
                  const match = matches.find((m) => m.job.id === e.target.value)
                  if (match) setActiveJob(match.job)
                }}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-xs text-white focus:outline-none focus:border-brand-500"
              >
                {matches.map((m) => (
                  <option key={m.job.id} value={m.job.id}>
                    {m.job.title} — {m.job.company} ({m.readiness})
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        {/* Selected Job Posting Insights & Description Toggle */}
        {activeJob?.description && (
          <div className="pt-3 border-t border-slate-800/80 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-slate-300 flex items-center space-x-1.5">
                <Building2 className="h-3.5 w-3.5 text-brand-400" />
                <span>Job Context & Key Requirements ({activeJob.company})</span>
              </span>
              <span className="text-[10px] text-slate-500 font-mono">{activeJob.location} • {activeJob.salary_range}</span>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed bg-slate-950/60 p-3 rounded-xl border border-slate-800">
              {isJobDescExpanded || activeJob.description.length <= 180
                ? activeJob.description
                : `${activeJob.description.slice(0, 180)}...`}
            </p>
            {activeJob.description.length > 180 && (
              <button
                onClick={() => setIsJobDescExpanded(!isJobDescExpanded)}
                className="text-[11px] font-medium text-brand-400 hover:text-brand-300 transition-colors flex items-center space-x-1"
              >
                <span>{isJobDescExpanded ? 'Show less' : 'Show full posting description'}</span>
                {isJobDescExpanded ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
              </button>
            )}
          </div>
        )}
      </div>

      {isLoading ? (
        <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-12 text-center space-y-4">
          <div className="h-10 w-10 border-3 border-brand-500/20 border-t-brand-500 rounded-full animate-spin mx-auto" />
          <h3 className="text-lg font-semibold text-white">Calibrating Interview Q-Bank & STAR Scenarios...</h3>
          <p className="text-xs text-slate-400">Matching difficulty against your candidate tiers and analyzing job specifics.</p>
        </div>
      ) : prepKit ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left 2 Columns: Technical Qs & STAR Behavioral */}
          <div className="lg:col-span-2 space-y-6">
            {/* Technical Questions Bank */}
            <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
              <div className="flex items-center space-x-2 pb-3 border-b border-slate-800">
                <Layers className="h-4 w-4 text-brand-400" />
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                  Technical Question Bank (Calibrated by Skill Tier)
                </h3>
              </div>

              <div className="space-y-4">
                {prepKit.technical_questions?.map((tq: any, idx: number) => {
                  const isAdvanced = tq.difficulty.includes('Advanced')
                  const isGap = tq.difficulty.includes('Gap')
                  const itemKey = `tech_${idx}`
                  const currentAnswer = userAnswers[itemKey] || ''
                  const result = scoringResults[itemKey]
                  const scoring = !!isScoring[itemKey]
                  const isCopied = copiedKey === itemKey

                  return (
                    <div
                      key={idx}
                      className="p-4 rounded-xl bg-slate-950 border border-slate-800/80 space-y-3"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-brand-400">{tq.skill_targeted}</span>
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          isAdvanced
                            ? 'bg-ready/20 text-emerald-300 border border-ready/40'
                            : isGap
                            ? 'bg-gap/20 text-rose-300 border border-gap/40'
                            : 'bg-developing/20 text-amber-300 border border-developing/40'
                        }`}>
                          {tq.difficulty}
                        </span>
                      </div>
                      <p className="text-xs font-semibold text-white leading-relaxed">
                        {tq.question}
                      </p>
                      <p className="text-[11px] text-slate-400 italic bg-slate-900/80 p-2.5 rounded-lg border border-slate-800">
                        <span className="font-semibold text-slate-300 not-italic">Suggested Angle: </span>
                        {tq.sample_answer_guide}
                      </p>

                      {/* Interactive Practice & AI Scoring Box */}
                      <div className="pt-2 border-t border-slate-800/80 space-y-2">
                        <div className="flex items-center justify-between">
                          <label className="text-[11px] font-medium text-slate-300 flex items-center space-x-1.5">
                            <Sparkles className="h-3.5 w-3.5 text-brand-400" />
                            <span>Practice Your Response & Score</span>
                          </label>
                          <span className="text-[10px] text-slate-500 font-mono">
                            {currentAnswer.trim() ? `${currentAnswer.trim().split(/\s+/).length} words` : 'Draft your answer'}
                          </span>
                        </div>

                        <textarea
                          rows={3}
                          value={currentAnswer}
                          onChange={(e) => setUserAnswers((prev) => ({ ...prev, [itemKey]: e.target.value }))}
                          placeholder="Type how you would answer this in an interview..."
                          className="w-full p-2.5 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all leading-relaxed"
                        />

                        <div className="flex justify-end">
                          <button
                            onClick={() => handleScoreAnswer(itemKey, tq.question, tq.skill_targeted, tq.difficulty)}
                            disabled={scoring || !currentAnswer.trim()}
                            className="px-3 py-1.5 rounded-lg bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold shadow-md shadow-brand-600/20 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-1.5 transition-all"
                          >
                            {scoring ? (
                              <>
                                <div className="h-3.5 w-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                <span>Evaluating against profile...</span>
                              </>
                            ) : (
                              <>
                                <Send className="h-3.5 w-3.5" />
                                <span>Score & Reframe Answer</span>
                              </>
                            )}
                          </button>
                        </div>

                        {/* Feedback & Reframed Answer Card */}
                        {result && (
                          <div className="mt-3 p-3.5 rounded-xl bg-slate-900/90 border border-brand-500/30 space-y-2.5 animate-fadeIn">
                            <div className="flex items-center justify-between">
                              <div className="flex items-center space-x-2">
                                <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                                  result.score_label === 'Strong'
                                    ? 'bg-ready/20 text-emerald-300 border border-ready/40'
                                    : result.score_label === 'Good'
                                    ? 'bg-developing/20 text-amber-300 border border-developing/40'
                                    : 'bg-rose-500/20 text-rose-300 border border-rose-500/40'
                                }`}>
                                  Score: {result.score_value}/10 • {result.score_label}
                                </span>
                              </div>
                              <span className="text-[10px] text-slate-400 font-mono">
                                Grounded AI Assessment
                              </span>
                            </div>

                            <p className="text-xs text-slate-300 leading-relaxed">
                              {result.feedback}
                            </p>

                            {/* Strengths & Improvements */}
                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] pt-1">
                              {result.strengths?.length > 0 && (
                                <div className="p-2 rounded-lg bg-emerald-950/20 border border-emerald-800/30 space-y-1">
                                  <span className="font-semibold text-emerald-400 flex items-center space-x-1 text-[10px]">
                                    <CheckCircle2 className="h-3 w-3" />
                                    <span>Strengths</span>
                                  </span>
                                  <ul className="list-disc list-inside text-emerald-200/80 space-y-0.5 text-[10.5px]">
                                    {result.strengths.map((s: string, si: number) => (
                                      <li key={si}>{s}</li>
                                    ))}
                                  </ul>
                                </div>
                              )}

                              {result.improvements?.length > 0 && (
                                <div className="p-2 rounded-lg bg-amber-950/20 border border-amber-800/30 space-y-1">
                                  <span className="font-semibold text-amber-400 flex items-center space-x-1 text-[10px]">
                                    <AlertCircle className="h-3 w-3" />
                                    <span>Suggested Enhancements</span>
                                  </span>
                                  <ul className="list-disc list-inside text-amber-200/80 space-y-0.5 text-[10.5px]">
                                    {result.improvements.map((imp: string, ii: number) => (
                                      <li key={ii}>{imp}</li>
                                    ))}
                                  </ul>
                                </div>
                              )}
                            </div>

                            {/* Reframed Answer */}
                            <div className="pt-2 border-t border-slate-800 space-y-1.5">
                              <div className="flex items-center justify-between">
                                <span className="text-[11px] font-bold text-brand-300 flex items-center space-x-1">
                                  <Sparkles className="h-3 w-3 text-brand-400" />
                                  <span>Grounded Reframed Answer (No Hallucinated Experience)</span>
                                </span>
                                <button
                                  onClick={() => handleCopy(itemKey, result.reframed_answer)}
                                  className="text-[10px] text-slate-400 hover:text-white flex items-center space-x-1 px-2 py-0.5 rounded bg-slate-800 border border-slate-700 transition-colors"
                                >
                                  {isCopied ? <Check className="h-3 w-3 text-emerald-400" /> : <Copy className="h-3 w-3" />}
                                  <span>{isCopied ? 'Copied' : 'Copy'}</span>
                                </button>
                              </div>
                              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-200 leading-relaxed font-sans whitespace-pre-line">
                                {result.reframed_answer}
                              </div>
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>

            {/* STAR Behavioral Questions */}
            <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
              <div className="flex items-center space-x-2 pb-3 border-b border-slate-800">
                <Sparkles className="h-4 w-4 text-amber-400" />
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                  STAR Behavioral Scenarios (Tied to Your Real Resume)
                </h3>
              </div>

              <div className="space-y-3">
                {prepKit.star_questions?.map((sq: any, idx: number) => {
                  const isOpen = openStarIdx === idx
                  return (
                    <div
                      key={idx}
                      className="rounded-xl bg-slate-950 border border-slate-800/80 overflow-hidden"
                    >
                      <button
                        onClick={() => setOpenStarIdx(isOpen ? null : idx)}
                        className="w-full p-4 text-left flex items-start justify-between gap-3 hover:bg-slate-900/60 transition-all"
                      >
                        <div>
                          <p className="text-xs font-bold text-white">{sq.question}</p>
                          <p className="text-[11px] text-brand-400 mt-1 font-mono">{sq.resume_context}</p>
                        </div>
                        {isOpen ? <ChevronUp className="h-4 w-4 text-slate-400 shrink-0" /> : <ChevronDown className="h-4 w-4 text-slate-400 shrink-0" />}
                      </button>

                      {isOpen && (
                        <div className="p-4 pt-0 border-t border-slate-800/60 space-y-2 bg-slate-900/40 text-xs">
                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-3">
                            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
                              <span className="font-bold text-brand-400 uppercase text-[10px]">Situation: </span>
                              <span className="text-slate-300 text-[11px]">{sq.suggested_star_framework?.Situation}</span>
                            </div>
                            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
                              <span className="font-bold text-indigo-400 uppercase text-[10px]">Task: </span>
                              <span className="text-slate-300 text-[11px]">{sq.suggested_star_framework?.Task}</span>
                            </div>
                            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
                              <span className="font-bold text-emerald-400 uppercase text-[10px]">Action: </span>
                              <span className="text-slate-300 text-[11px]">{sq.suggested_star_framework?.Action}</span>
                            </div>
                            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
                              <span className="font-bold text-amber-400 uppercase text-[10px]">Result: </span>
                              <span className="text-slate-300 text-[11px]">{sq.suggested_star_framework?.Result}</span>
                            </div>
                          </div>

                          {/* STAR Practice Box */}
                          {(() => {
                            const starKey = `star_${idx}`
                            const currentAnswer = userAnswers[starKey] || ''
                            const result = scoringResults[starKey]
                            const scoring = !!isScoring[starKey]
                            const isCopied = copiedKey === starKey

                            return (
                              <div className="pt-3 mt-2 border-t border-slate-800 space-y-2">
                                <div className="flex items-center justify-between">
                                  <label className="text-[11px] font-medium text-slate-300 flex items-center space-x-1.5">
                                    <Sparkles className="h-3.5 w-3.5 text-amber-400" />
                                    <span>Draft Your STAR Story & Score</span>
                                  </label>
                                  <span className="text-[10px] text-slate-500 font-mono">
                                    {currentAnswer.trim() ? `${currentAnswer.trim().split(/\s+/).length} words` : 'Draft your answer'}
                                  </span>
                                </div>

                                <textarea
                                  rows={3}
                                  value={currentAnswer}
                                  onChange={(e) => setUserAnswers((prev) => ({ ...prev, [starKey]: e.target.value }))}
                                  placeholder="Describe how you handled this situation (Situation, Task, Action, Result)..."
                                  className="w-full p-2.5 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all leading-relaxed"
                                />

                                <div className="flex justify-end">
                                  <button
                                    onClick={() => handleScoreAnswer(starKey, sq.question, "Behavioral & STAR Leadership")}
                                    disabled={scoring || !currentAnswer.trim()}
                                    className="px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-500 text-white text-xs font-semibold shadow-md shadow-amber-600/20 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-1.5 transition-all"
                                  >
                                    {scoring ? (
                                      <>
                                        <div className="h-3.5 w-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                        <span>Evaluating against profile...</span>
                                      </>
                                    ) : (
                                      <>
                                        <Send className="h-3.5 w-3.5" />
                                        <span>Score & Reframe STAR Story</span>
                                      </>
                                    )}
                                  </button>
                                </div>

                                {result && (
                                  <div className="mt-3 p-3.5 rounded-xl bg-slate-950 border border-amber-500/30 space-y-2.5 animate-fadeIn">
                                    <div className="flex items-center justify-between">
                                      <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                                        result.score_label === 'Strong'
                                          ? 'bg-ready/20 text-emerald-300 border border-ready/40'
                                          : result.score_label === 'Good'
                                          ? 'bg-developing/20 text-amber-300 border border-developing/40'
                                          : 'bg-rose-500/20 text-rose-300 border border-rose-500/40'
                                      }`}>
                                        Score: {result.score_value}/10 • {result.score_label}
                                      </span>
                                      <span className="text-[10px] text-slate-400 font-mono">STAR Alignment Assessment</span>
                                    </div>

                                    <p className="text-xs text-slate-300 leading-relaxed">{result.feedback}</p>

                                    <div className="pt-2 border-t border-slate-800 space-y-1.5">
                                      <div className="flex items-center justify-between">
                                        <span className="text-[11px] font-bold text-amber-300 flex items-center space-x-1">
                                          <Sparkles className="h-3 w-3 text-amber-400" />
                                          <span>Reframed STAR Narrative (Grounded in Verified Experience)</span>
                                        </span>
                                        <button
                                          onClick={() => handleCopy(starKey, result.reframed_answer)}
                                          className="text-[10px] text-slate-400 hover:text-white flex items-center space-x-1 px-2 py-0.5 rounded bg-slate-800 border border-slate-700 transition-colors"
                                        >
                                          {isCopied ? <Check className="h-3 w-3 text-emerald-400" /> : <Copy className="h-3 w-3" />}
                                          <span>{isCopied ? 'Copied' : 'Copy'}</span>
                                        </button>
                                      </div>
                                      <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-200 leading-relaxed font-sans whitespace-pre-line">
                                        {result.reframed_answer}
                                      </div>
                                    </div>
                                  </div>
                                )}
                              </div>
                            )
                          })()}
                        </div>
                      )}
                    </div>
                  )
                })}
              </div>
            </div>
          </div>

          {/* Right Column: Readiness Checklist & Grounded FAQs */}
          <div className="space-y-6">
            {/* Readiness Checklist */}
            <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 shadow-lg space-y-3">
              <div className="flex items-center space-x-2 pb-2 border-b border-slate-800">
                <CheckSquare className="h-4 w-4 text-emerald-400" />
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">
                  Pre-Interview Readiness Checklist
                </h3>
              </div>

              <div className="space-y-2">
                {prepKit.readiness_checklist?.map((item: string, idx: number) => (
                  <label
                    key={idx}
                    className="flex items-start space-x-2.5 p-2 rounded-lg hover:bg-slate-950 cursor-pointer text-xs text-slate-300"
                  >
                    <input type="checkbox" className="mt-0.5 rounded border-slate-700 bg-slate-900 text-brand-600 focus:ring-0" />
                    <span>{item}</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Company & JD FAQs */}
            <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 shadow-lg space-y-3">
              <div className="flex items-center space-x-2 pb-2 border-b border-slate-800">
                <Building2 className="h-4 w-4 text-slate-300" />
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">
                  Company & Posting Insights
                </h3>
              </div>

              <div className="space-y-3">
                {prepKit.company_faqs?.map((faq: any, idx: number) => {
                  const isLong = faq.answer && faq.answer.length > 150
                  const isExpanded = !!expandedFaqs[idx]
                  return (
                    <div key={idx} className="p-3 rounded-xl bg-slate-950 border border-slate-800/80 space-y-1.5 transition-all">
                      <p className="text-xs font-bold text-white">{faq.question}</p>
                      <p className="text-[11px] text-slate-300 leading-relaxed">
                        {isLong && !isExpanded ? `${faq.answer.slice(0, 150)}...` : faq.answer}
                      </p>
                      {isLong && (
                        <button
                          onClick={() => toggleFaq(idx)}
                          className="text-[10px] font-medium text-brand-400 hover:text-brand-300 transition-colors flex items-center space-x-0.5 mt-1"
                        >
                          <span>{isExpanded ? 'Show less' : 'Show more'}</span>
                          {isExpanded ? <ChevronUp className="h-3 w-3 inline" /> : <ChevronDown className="h-3 w-3 inline" />}
                        </button>
                      )}
                      <div className="pt-1 flex items-center space-x-1 text-[10px] text-slate-500 font-mono">
                        <ShieldCheck className="h-3 w-3 text-brand-400" />
                        <span>{faq.source_type}</span>
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  )
}
