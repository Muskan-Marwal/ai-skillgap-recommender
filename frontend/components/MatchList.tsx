'use client'

import React, { useState } from 'react'
import { 
  CheckCircle2, 
  AlertCircle, 
  XCircle, 
  MapPin, 
  DollarSign, 
  ExternalLink, 
  Sparkles, 
  ThumbsUp, 
  ThumbsDown, 
  Check, 
  Briefcase, 
  HelpCircle,
  Mic,
  ArrowUpRight,
  Heart
} from 'lucide-react'

interface MatchListProps {
  matches: any[]
  profile?: any
  onToggleJobAction?: (job: any, readiness: string, actionType: 'save' | 'apply') => void
  onSelectJobForExplain: (match: any) => void
  onSelectJobForPrep: (match: any) => void
  onLogFeedback: (jobId: string, thumbsUp: boolean | null, applied: boolean) => void
  isLoading: boolean
  targetRole: string
  activeLocation?: string
  onLocationChange?: (loc: string) => void
}

export const MatchList: React.FC<MatchListProps> = ({
  matches,
  profile,
  onToggleJobAction,
  onSelectJobForExplain,
  onSelectJobForPrep,
  onLogFeedback,
  isLoading,
  targetRole,
  activeLocation = 'Remote',
  onLocationChange
}) => {
  const [feedbackState, setFeedbackState] = useState<Record<string, { thumbs: boolean | null; applied: boolean }>>({})
  const [filterReadiness, setFilterReadiness] = useState<string>('ALL')

  const handleThumb = (jobId: string, val: boolean) => {
    const curr = feedbackState[jobId] || { thumbs: null, applied: false }
    const newThumb = curr.thumbs === val ? null : val
    const updated = { ...curr, thumbs: newThumb }
    setFeedbackState({ ...feedbackState, [jobId]: updated })
    onLogFeedback(jobId, newThumb, updated.applied)
  }

  const handleApplied = (jobId: string) => {
    const curr = feedbackState[jobId] || { thumbs: null, applied: false }
    const newApplied = !curr.applied
    const updated = { ...curr, applied: newApplied }
    setFeedbackState({ ...feedbackState, [jobId]: updated })
    onLogFeedback(jobId, updated.thumbs, newApplied)
  }

  const filteredMatches = matches.filter((m) => {
    if (filterReadiness === 'ALL') return true
    return m.readiness === filterReadiness
  })

  if (isLoading) {
    return (
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-12 text-center space-y-4">
        <div className="h-10 w-10 border-3 border-brand-500/20 border-t-brand-500 rounded-full animate-spin mx-auto" />
        <h3 className="text-lg font-semibold text-white">Pulling Scoped Live Jobs & Computing Readiness...</h3>
        <p className="text-sm text-slate-400 max-w-md mx-auto">
          Querying remote job aggregators for "{targetRole}" ({activeLocation}) and evaluating evidence-weighted skill alignment.
        </p>
      </div>
    )
  }

  if (!matches || matches.length === 0) {
    return (
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-10 text-center space-y-3">
        <Briefcase className="h-8 w-8 text-slate-500 mx-auto" />
        <h3 className="text-base font-semibold text-slate-200">No Matched Postings Yet</h3>
        <p className="text-sm text-slate-400">
          Upload your resume and click "Fetch Scoped Jobs" to view ranked matches and readiness ratings.
        </p>
      </div>
    )
  }

  const readyCount = matches.filter((m) => m.readiness === 'Ready').length
  const devCount = matches.filter((m) => m.readiness === 'Developing').length
  const gapCount = matches.filter((m) => m.readiness === 'Skill Gap').length

  return (
    <div className="space-y-5">
      {/* Top Header & Filters */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-slate-900/90 border border-slate-800 p-4 rounded-xl">
        <div>
          <h2 className="text-base font-bold text-white flex items-center space-x-2 flex-wrap">
            <span>Scoped Live Matches for</span>
            <span className="text-brand-400 font-semibold">"{targetRole}"</span>
            <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 font-mono">
              {matches.length} Postings
            </span>
          </h2>
          <p className="text-xs text-slate-400 mt-0.5 flex items-center space-x-2">
            <span>Ranked by Evidence-Weighted Skill Overlap</span>
            <span>•</span>
            <span className="flex items-center space-x-1 text-brand-300 font-medium">
              <MapPin className="h-3 w-3" />
              <span>Location: {activeLocation}</span>
            </span>
          </p>
        </div>

        {/* Global Location Quick Switcher & Readiness Filter Pills */}
        <div className="flex items-center gap-2 flex-wrap">
          {onLocationChange && (
            <div className="bg-slate-950 px-2.5 py-1 rounded-lg border border-slate-800 flex items-center space-x-1.5">
              <MapPin className="h-3.5 w-3.5 text-brand-400" />
              <select
                value={activeLocation}
                onChange={(e) => onLocationChange(e.target.value)}
                className="bg-transparent text-xs text-slate-200 focus:outline-none cursor-pointer"
              >
                <option value="Remote" className="bg-slate-900 text-white">Remote (Global)</option>
                <option value="San Francisco, CA" className="bg-slate-900 text-white">San Francisco (US)</option>
                <option value="New York, NY" className="bg-slate-900 text-white">New York (US)</option>
                <option value="Austin, TX" className="bg-slate-900 text-white">Austin (US)</option>
                <option value="London, UK" className="bg-slate-900 text-white">London (UK)</option>
                <option value="Berlin, Germany" className="bg-slate-900 text-white">Berlin (EU)</option>
                <option value="Bengaluru, India" className="bg-slate-900 text-white">Bengaluru (India)</option>
              </select>
            </div>
          )}

          <div className="flex items-center space-x-1.5 overflow-x-auto">
            <button
              onClick={() => setFilterReadiness('ALL')}
              className={`px-2.5 py-1 rounded-lg text-xs font-medium transition-all ${
                filterReadiness === 'ALL'
                  ? 'bg-brand-600 text-white'
                  : 'bg-slate-950 text-slate-400 hover:text-slate-200 border border-slate-800'
              }`}
            >
              All ({matches.length})
            </button>

          <button
            onClick={() => setFilterReadiness('Ready')}
            className={`px-2.5 py-1 rounded-lg text-xs font-medium transition-all flex items-center space-x-1 ${
              filterReadiness === 'Ready'
                ? 'bg-ready text-white'
                : 'bg-slate-950 text-emerald-400 hover:bg-slate-900 border border-ready/30'
            }`}
          >
            <span>Ready ({readyCount})</span>
          </button>
          <button
            onClick={() => setFilterReadiness('Developing')}
            className={`px-2.5 py-1 rounded-lg text-xs font-medium transition-all flex items-center space-x-1 ${
              filterReadiness === 'Developing'
                ? 'bg-developing text-white'
                : 'bg-slate-950 text-amber-400 hover:bg-slate-900 border border-developing/30'
            }`}
          >
            <span>Developing ({devCount})</span>
          </button>
            <button
              onClick={() => setFilterReadiness('Skill Gap')}
              className={`px-2.5 py-1 rounded-lg text-xs font-medium transition-all flex items-center space-x-1 ${
                filterReadiness === 'Skill Gap'
                  ? 'bg-gap text-white'
                  : 'bg-slate-950 text-rose-400 hover:bg-slate-900 border border-gap/30'
              }`}
            >
              <span>Skill Gap ({gapCount})</span>
            </button>
          </div>
        </div>
      </div>

      {/* Cards List */}
      <div className="space-y-4">
        {filteredMatches.map((match) => {
          const { job, match_score, readiness, matched_skills, partial_skills, missing_skills } = match
          const fb = feedbackState[job.id] || { thumbs: null, applied: false }
          const isSaved = profile?.saved_jobs?.some((j: any) => j.job_id === job.id)
          const isApplied = profile?.applied_jobs?.some((j: any) => j.job_id === job.id) || fb.applied

          const isReady = readiness === 'Ready'
          const isDev = readiness === 'Developing'

          return (
            <div
              key={job.id}
              className={`bg-slate-900/90 border rounded-2xl p-5 sm:p-6 transition-all hover:shadow-xl hover:shadow-black/50 ${
                isReady
                  ? 'border-ready/40 hover:border-ready/70'
                  : isDev
                  ? 'border-developing/40 hover:border-developing/70'
                  : 'border-slate-800 hover:border-slate-700'
              }`}
            >
              {/* Card Top: Title, Company, Score & Readiness Badge */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
                <div>
                  <div className="flex items-center space-x-2 flex-wrap gap-y-1">
                    <h3 className="text-lg font-bold text-white tracking-tight">{job.title}</h3>
                    <span className="text-xs px-2 py-0.5 rounded-md bg-slate-800 text-slate-300 font-medium">
                      {job.company}
                    </span>
                    <span className="text-[11px] px-2 py-0.5 rounded-md bg-slate-950 text-slate-400 border border-slate-800">
                      {job.source}
                    </span>
                  </div>
                  <div className="flex items-center space-x-4 text-xs text-slate-400 mt-1.5">
                    <span className="flex items-center space-x-1">
                      <MapPin className="h-3.5 w-3.5 text-slate-500" />
                      <span>{job.location}</span>
                    </span>
                    {job.salary_range && (
                      <span className="flex items-center space-x-1 text-emerald-400 font-medium">
                        <DollarSign className="h-3.5 w-3.5" />
                        <span>{job.salary_range}</span>
                      </span>
                    )}
                  </div>
                </div>

                {/* Score & Readiness Pill */}
                <div className="flex items-center space-x-3 self-start sm:self-auto">
                  <div className="text-right">
                    <div className="text-xl font-extrabold text-white font-mono leading-none">
                      {match_score}<span className="text-xs text-slate-400 font-normal">/100</span>
                    </div>
                    <span className="text-[10px] text-slate-400 uppercase tracking-wider">Fit Score</span>
                  </div>

                  <div
                    className={`px-3 py-1.5 rounded-xl border text-xs font-bold flex items-center space-x-1.5 shadow-sm ${
                      isReady
                        ? 'bg-ready-light/20 text-emerald-300 border-ready/50 shadow-ready/10'
                        : isDev
                        ? 'bg-developing-light/20 text-amber-300 border-developing/50 shadow-developing/10'
                        : 'bg-gap-light/20 text-rose-300 border-gap/50 shadow-gap/10'
                    }`}
                  >
                    {isReady ? (
                      <CheckCircle2 className="h-4 w-4 text-ready" />
                    ) : isDev ? (
                      <AlertCircle className="h-4 w-4 text-developing" />
                    ) : (
                      <XCircle className="h-4 w-4 text-gap" />
                    )}
                    <span>{readiness}</span>
                  </div>
                </div>
              </div>

              {/* Description snippet */}
              <p className="text-xs text-slate-300 line-clamp-2 leading-relaxed mb-4">
                {job.description}
              </p>

              {/* Skills Breakdown Grid */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3 p-3.5 rounded-xl bg-slate-950/80 border border-slate-800/80 mb-4">
                {/* Matched Skills */}
                <div>
                  <p className="text-[11px] font-semibold text-emerald-400 uppercase tracking-wider mb-2 flex items-center space-x-1">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>Matched ({matched_skills.length})</span>
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {matched_skills.length > 0 ? (
                      matched_skills.map((m: any, idx: number) => (
                        <span
                          key={idx}
                          title={m.evidence_str}
                          className="px-2 py-0.5 rounded-md bg-ready/10 border border-ready/30 text-emerald-300 text-[11px] font-medium cursor-help"
                        >
                          {m.skill} <span className="text-[9px] opacity-75 font-mono">({m.tier[0]})</span>
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-slate-500">None directly matched</span>
                    )}
                  </div>
                </div>

                {/* Transferable Skills */}
                <div>
                  <p className="text-[11px] font-semibold text-amber-400 uppercase tracking-wider mb-2 flex items-center space-x-1">
                    <Sparkles className="h-3.5 w-3.5" />
                    <span>Transferable ({partial_skills.length})</span>
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {partial_skills.length > 0 ? (
                      partial_skills.map((p: any, idx: number) => (
                        <span
                          key={idx}
                          title={p.evidence_str}
                          className="px-2 py-0.5 rounded-md bg-developing/10 border border-developing/30 text-amber-300 text-[11px] font-medium cursor-help"
                        >
                          {p.skill} → {p.related_to}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-slate-500">No transferables</span>
                    )}
                  </div>
                </div>

                {/* Missing Skills */}
                <div>
                  <p className="text-[11px] font-semibold text-rose-400 uppercase tracking-wider mb-2 flex items-center space-x-1">
                    <XCircle className="h-3.5 w-3.5" />
                    <span>Skill Gaps ({missing_skills.length})</span>
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {missing_skills.length > 0 ? (
                      missing_skills.map((gap: string, idx: number) => (
                        <span
                          key={idx}
                          className="px-2 py-0.5 rounded-md bg-gap/10 border border-gap/30 text-rose-300 text-[11px] font-medium"
                        >
                          {gap}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-emerald-400">Zero skill gaps!</span>
                    )}
                  </div>
                </div>
              </div>

              {/* Bottom Actions Row */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2">
                {/* Left: Explain & Interview Prep triggers */}
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => onSelectJobForExplain(match)}
                    className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 flex items-center space-x-1.5 transition-all"
                  >
                    <HelpCircle className="h-3.5 w-3.5 text-brand-400" />
                    <span>Explain Skill Gap</span>
                  </button>

                  <button
                    onClick={() => onSelectJobForPrep(match)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all ${
                      isReady
                        ? 'bg-ready/20 text-emerald-300 border border-ready/50 hover:bg-ready/30'
                        : 'bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700'
                    }`}
                  >
                    <Mic className="h-3.5 w-3.5 text-emerald-400" />
                    <span>{isReady ? 'Ready — Prep Interview' : 'Prep Interview'}</span>
                  </button>
                </div>

                {/* Right: Save / Like, Applied, Thumbs & External Link */}
                <div className="flex items-center space-x-2 self-end sm:self-auto flex-wrap gap-y-1.5">
                  {/* Like / Save Button */}
                  <button
                    onClick={() => onToggleJobAction && onToggleJobAction(job, readiness, 'save')}
                    className={`px-2.5 py-1.5 rounded-lg text-xs font-medium border flex items-center space-x-1.5 transition-all ${
                      isSaved
                        ? 'bg-rose-500/20 text-rose-300 border-rose-500/40 shadow-sm'
                        : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                    }`}
                    title={isSaved ? 'Remove from Saved' : 'Save job to profile'}
                  >
                    <Heart className={`h-3.5 w-3.5 ${isSaved ? 'fill-rose-400 text-rose-400' : ''}`} />
                    <span>{isSaved ? 'Saved' : 'Save'}</span>
                  </button>

                  {/* Applied Button */}
                  <button
                    onClick={() => {
                      handleApplied(job.id)
                      if (onToggleJobAction) {
                        onToggleJobAction(job, readiness, 'apply')
                      }
                    }}
                    className={`px-2.5 py-1.5 rounded-lg text-xs font-medium border flex items-center space-x-1.5 transition-all ${
                      isApplied
                        ? 'bg-ready/20 text-emerald-300 border-ready/50 shadow-sm'
                        : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                    }`}
                    title={isApplied ? 'Applied to this job' : 'Mark as applied'}
                  >
                    <Check className="h-3.5 w-3.5" />
                    <span>{isApplied ? 'Applied' : 'Mark Applied'}</span>
                  </button>

                  {/* Thumbs up / down feedback */}
                  <div className="flex items-center space-x-1 bg-slate-950 p-1 rounded-lg border border-slate-800">
                    <button
                      onClick={() => handleThumb(job.id, true)}
                      className={`p-1.5 rounded-md text-xs transition-all ${
                        fb.thumbs === true
                          ? 'bg-brand-600 text-white'
                          : 'text-slate-400 hover:text-slate-200'
                      }`}
                      title="Good match"
                    >
                      <ThumbsUp className="h-3.5 w-3.5" />
                    </button>
                    <button
                      onClick={() => handleThumb(job.id, false)}
                      className={`p-1.5 rounded-md text-xs transition-all ${
                        fb.thumbs === false
                          ? 'bg-rose-600 text-white'
                          : 'text-slate-400 hover:text-slate-200'
                      }`}
                      title="Poor match"
                    >
                      <ThumbsDown className="h-3.5 w-3.5" />
                    </button>
                  </div>

                  {/* View JD link */}
                  {job.url && (
                    <a
                      href={job.url}
                      target="_blank"
                      rel="noreferrer"
                      className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 text-xs"
                      title="Open Job Posting"
                    >
                      <ExternalLink className="h-3.5 w-3.5" />
                    </a>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
