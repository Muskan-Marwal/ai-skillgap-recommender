'use client'

import React, { useState } from 'react'
import { FileText, Sparkles, CheckCircle2, AlertCircle, XCircle, ArrowRight } from 'lucide-react'

interface ManualJDViewProps {
  profile: any
  onOpenExplain: (match: any) => void
  onOpenPrep: (match: any) => void
}

export const ManualJDView: React.FC<ManualJDViewProps> = ({ profile, onOpenExplain, onOpenPrep }) => {
  const [title, setTitle] = useState('')
  const [company, setCompany] = useState('')
  const [jdText, setJdText] = useState('')
  const [matchResult, setMatchResult] = useState<any>(null)
  const [isLoading, setIsLoading] = useState(false)

  const handleAnalyze = async () => {
    if (!profile || !jdText.trim()) return
    setIsLoading(true)
    try {
      const res = await fetch('/api/jobs/manual-match', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: profile.profile_id,
          jd_title: title.trim() || 'Target Position',
          jd_company: company.trim() || 'Target Employer',
          jd_text: jdText.trim()
        })
      })
      if (res.ok) {
        const data = await res.json()
        setMatchResult(data)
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
        <FileText className="h-8 w-8 text-slate-500 mx-auto" />
        <h3 className="text-base font-semibold text-slate-200">No Candidate Profile Found</h3>
        <p className="text-sm text-slate-400">Please upload a resume first to evaluate against custom job descriptions.</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 sm:p-7 shadow-xl space-y-2">
        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-slate-800 text-slate-300 text-xs font-semibold uppercase tracking-wider">
          <FileText className="h-3.5 w-3.5 text-brand-400" />
          <span>Secondary Optional Tool</span>
        </div>
        <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
          Single Job Description Analyzer
        </h2>
        <p className="text-xs text-slate-400">
          Have a specific JD from LinkedIn or a recruiter email? Paste it below to run an instant evidence-weighted readiness check.
        </p>
      </div>

      {/* Input Box */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Job Title</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Lead Platform Engineer"
              className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-brand-500"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Company Name</label>
            <input
              type="text"
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              placeholder="e.g. Stripe, Airbnb, etc."
              className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-brand-500"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1.5">Job Description & Requirements</label>
          <textarea
            rows={8}
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
            placeholder="Paste the full job description, required skills, and responsibilities here..."
            className="w-full p-3.5 rounded-xl bg-slate-950 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-brand-500 font-mono"
          />
        </div>

        <button
          onClick={handleAnalyze}
          disabled={isLoading || !jdText.trim()}
          className="w-full py-3 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold shadow-lg shadow-brand-600/30 disabled:opacity-50 transition-all flex items-center justify-center space-x-2"
        >
          {isLoading ? (
            <span>Evaluating Candidate Evidence Against JD...</span>
          ) : (
            <>
              <Sparkles className="h-4 w-4" />
              <span>Evaluate Match & Readiness</span>
            </>
          )}
        </button>
      </div>

      {/* Result Card */}
      {matchResult && (
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4 animate-in fade-in">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-800">
            <div>
              <h3 className="text-lg font-bold text-white">{matchResult.job.title}</h3>
              <p className="text-xs text-slate-400">{matchResult.job.company}</p>
            </div>

            <div className="flex items-center space-x-3">
              <div className="text-right">
                <div className="text-xl font-extrabold text-white font-mono">
                  {matchResult.match_score}<span className="text-xs text-slate-400 font-normal">/100</span>
                </div>
                <span className="text-[10px] text-slate-400 uppercase">Fit Score</span>
              </div>

              <div className={`px-3 py-1.5 rounded-xl border text-xs font-bold flex items-center space-x-1.5 ${
                matchResult.readiness === 'Ready'
                  ? 'bg-ready/20 text-emerald-300 border-ready/50'
                  : matchResult.readiness === 'Developing'
                  ? 'bg-developing/20 text-amber-300 border-developing/50'
                  : 'bg-gap/20 text-rose-300 border-gap/50'
              }`}>
                <span>{matchResult.readiness}</span>
              </div>
            </div>
          </div>

          <p className="text-xs text-slate-300 leading-relaxed italic bg-slate-950 p-3 rounded-xl border border-slate-800">
            "{matchResult.explanation}"
          </p>

          <div className="flex items-center space-x-3 pt-2">
            <button
              onClick={() => onOpenExplain(matchResult)}
              className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700"
            >
              Explain Skill Gap
            </button>
            <button
              onClick={() => onOpenPrep(matchResult)}
              className="px-3.5 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold shadow-md"
            >
              Generate Interview Prep Kit
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
