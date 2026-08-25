'use client'

import React, { useState, useEffect } from 'react'
import { 
  X, 
  Sparkles, 
  CheckCircle2, 
  AlertCircle, 
  XCircle, 
  HelpCircle, 
  Award,
  BookOpen
} from 'lucide-react'

interface ExplainModalProps {
  match: any
  profile: any
  isOpen: boolean
  onClose: () => void
}

export const ExplainModal: React.FC<ExplainModalProps> = ({
  match,
  profile,
  isOpen,
  onClose
}) => {
  const [explanation, setExplanation] = useState<string>('')
  const [isLoading, setIsLoading] = useState<boolean>(false)

  useEffect(() => {
    if (isOpen && match && profile) {
      fetchExplanation()
    }
  }, [isOpen, match])

  const fetchExplanation = async () => {
    setIsLoading(true)
    try {
      const res = await fetch('/api/match/explain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: profile.profile_id,
          job_id: match.job_id || match.job?.id
        })
      })
      if (res.ok) {
        const data = await res.json()
        setExplanation(data.explanation)
      } else {
        setExplanation(match.explanation || 'Evidence-grounded analysis compiled.')
      }
    } catch (e) {
      setExplanation(match.explanation || 'Evidence-grounded analysis compiled.')
    } finally {
      setIsLoading(false)
    }
  }

  if (!isOpen || !match) return null

  const { job, match_score, readiness, matched_skills, partial_skills, missing_skills } = match

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="bg-slate-900 border border-slate-700/80 rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto shadow-2xl p-6 space-y-6">
        {/* Header */}
        <div className="flex items-start justify-between pb-4 border-b border-slate-800">
          <div>
            <div className="inline-flex items-center space-x-1.5 px-2.5 py-0.5 rounded-full bg-brand-500/10 text-brand-400 text-xs font-semibold uppercase tracking-wider mb-1.5">
              <Sparkles className="h-3.5 w-3.5" />
              <span>Grounded Skill-Gap Audit</span>
            </div>
            <h2 className="text-xl font-bold text-white tracking-tight">{job?.title}</h2>
            <p className="text-xs text-slate-400 mt-0.5">{job?.company} • Fit Score: <span className="text-white font-mono font-bold">{match_score}/100</span> ({readiness})</p>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg bg-slate-800 text-slate-400 hover:text-white border border-slate-700 text-xs"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* LLM / Grounded Narrative Box */}
        <div className="p-4 rounded-xl bg-brand-950/40 border border-brand-500/30 space-y-2">
          <div className="flex items-center space-x-2 text-xs font-semibold text-brand-300">
            <BookOpen className="h-4 w-4 text-brand-400" />
            <span>Evidence-Grounded Recommendation Rationale</span>
          </div>
          {isLoading ? (
            <div className="py-4 text-center text-xs text-slate-400 animate-pulse">
              Synthesizing grounded explanation from candidate evidence strings...
            </div>
          ) : (
            <p className="text-xs text-slate-200 leading-relaxed font-sans">
              {explanation || match.explanation}
            </p>
          )}
        </div>

        {/* Evidence-Backed Skill Breakdown */}
        <div className="space-y-4">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
            Detailed Skill Evidence Verification
          </h3>

          {/* Matched Skills with exact years and contexts */}
          <div className="space-y-2">
            <p className="text-xs font-semibold text-emerald-400 flex items-center space-x-1.5">
              <CheckCircle2 className="h-3.5 w-3.5" />
              <span>Direct Matches with Verifiable Track Record ({matched_skills?.length || 0})</span>
            </p>
            <div className="space-y-1.5">
              {matched_skills?.map((m: any, idx: number) => (
                <div key={idx} className="p-2.5 rounded-lg bg-slate-950 border border-ready/20 flex flex-col sm:flex-row sm:items-center justify-between text-xs gap-1">
                  <div className="flex items-center space-x-2">
                    <span className="font-semibold text-white">{m.skill}</span>
                    <span className={`px-2 py-0.2 rounded text-[10px] font-bold ${
                      m.tier === 'Proven' ? 'bg-ready/20 text-emerald-300' : 'bg-developing/20 text-amber-300'
                    }`}>
                      {m.tier}
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-400 font-mono">{m.evidence_str}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Partial / Transferable skills */}
          {partial_skills && partial_skills.length > 0 && (
            <div className="space-y-2">
              <p className="text-xs font-semibold text-amber-400 flex items-center space-x-1.5">
                <Sparkles className="h-3.5 w-3.5" />
                <span>Transferable Graph Proxies ({partial_skills.length})</span>
              </p>
              <div className="space-y-1.5">
                {partial_skills.map((p: any, idx: number) => (
                  <div key={idx} className="p-2.5 rounded-lg bg-slate-950 border border-developing/20 flex flex-col sm:flex-row sm:items-center justify-between text-xs gap-1">
                    <span className="font-semibold text-white">{p.skill} <span className="text-slate-400 font-normal">bridges to</span> {p.related_to}</span>
                    <span className="text-[11px] text-slate-400 font-mono">{p.evidence_str}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Missing Skills */}
          {missing_skills && missing_skills.length > 0 && (
            <div className="space-y-2">
              <p className="text-xs font-semibold text-rose-400 flex items-center space-x-1.5">
                <XCircle className="h-3.5 w-3.5" />
                <span>Identified Skill Deltas / Prerequisites ({missing_skills.length})</span>
              </p>
              <div className="flex flex-wrap gap-2">
                {missing_skills.map((gap: string, idx: number) => (
                  <span key={idx} className="px-3 py-1.5 rounded-lg bg-gap/10 border border-gap/30 text-rose-300 text-xs font-medium">
                    {gap}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex justify-end pt-4 border-t border-slate-800">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-white text-xs font-semibold"
          >
            Close Analysis
          </button>
        </div>
      </div>
    </div>
  )
}
