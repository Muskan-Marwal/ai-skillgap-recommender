'use client'

import React, { useState, useEffect } from 'react'
import { 
  Sparkles, 
  Award, 
  FileCheck2, 
  ExternalLink, 
  ArrowRight, 
  CheckCircle2, 
  Radar, 
  Copy, 
  Check
} from 'lucide-react'
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar as RechartsRadar,
  ResponsiveContainer,
  Legend
} from 'recharts'

interface ResumeEnhanceViewProps {
  profile: any
  matches: any[]
}

export const ResumeEnhanceView: React.FC<ResumeEnhanceViewProps> = ({
  profile,
  matches
}) => {
  const [enhanceData, setEnhanceData] = useState<any>(null)
  const [isLoading, setIsLoading] = useState<boolean>(false)
  const [isTailoring, setIsTailoring] = useState<boolean>(false)
  const [tailoredResume, setTailoredResume] = useState<any>(null)
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null)
  const [selectedJobId, setSelectedJobId] = useState<string>('')

  useEffect(() => {
    if (matches && matches.length > 0 && !selectedJobId) {
      setSelectedJobId(matches[0].job.id)
    }
  }, [matches])

  useEffect(() => {
    if (profile?.profile_id) {
      loadEnhancement()
      loadExistingTailoredResume()
    }
  }, [profile?.profile_id, selectedJobId])

  const loadExistingTailoredResume = () => {
    if (profile?.tailored_resumes && selectedJobId) {
      const found = profile.tailored_resumes.find((t: any) => t.job_id === selectedJobId)
      setTailoredResume(found || null)
    } else {
      setTailoredResume(null)
    }
  }

  const loadEnhancement = async () => {
    setIsLoading(true)
    try {
      const res = await fetch('/api/resume/enhance', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: profile.profile_id,
          job_id: selectedJobId || undefined
        })
      })
      if (res.ok) {
        const data = await res.json()
        setEnhanceData(data)
      }
    } catch (e) {
      console.error(e)
    } finally {
      setIsLoading(false)
    }
  }

  const handleGenerateTailoredResume = async () => {
    if (!profile?.profile_id || !selectedJobId) return
    setIsTailoring(true)
    try {
      const res = await fetch('/api/resume/tailor', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: profile.profile_id,
          job_id: selectedJobId
        })
      })
      if (res.ok) {
        const data = await res.json()
        setTailoredResume(data)
      }
    } catch (e) {
      console.error(e)
    } finally {
      setIsTailoring(false)
    }
  }

  const handleCopy = (text: string, idx: number) => {
    navigator.clipboard.writeText(text)
    setCopiedIdx(idx)
    setTimeout(() => setCopiedIdx(null), 2000)
  }

  if (!profile) {
    return (
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-10 text-center space-y-3">
        <Sparkles className="h-8 w-8 text-slate-500 mx-auto" />
        <h3 className="text-base font-semibold text-slate-200">No Profile Loaded</h3>
        <p className="text-sm text-slate-400">Upload a resume to generate ATS-tailored rewrite suggestions and skill radar diagrams.</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 sm:p-7 shadow-xl space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-brand-500/10 text-brand-400 text-xs font-semibold uppercase tracking-wider mb-2">
              <Sparkles className="h-3.5 w-3.5" />
              <span>Resume Optimization & Visual Radar</span>
            </div>
            <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
              ATS Rewriter & Skill Coverage Radar
            </h2>
            <p className="text-xs text-slate-400">
              High-impact Google XYZ bullet points, multi-dimensional coverage radar, and free certifications for foundational gaps.
            </p>
          </div>

          {/* Job Target Selector */}
          {matches && matches.length > 0 && (
            <div className="min-w-[240px]">
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Tailor For Job</label>
              <select
                value={selectedJobId}
                onChange={(e) => setSelectedJobId(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-xs text-white focus:outline-none focus:border-brand-500"
              >
                {matches.map((m) => (
                  <option key={m.job.id} value={m.job.id}>
                    {m.job.title} — {m.job.company}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
      </div>

      {isLoading ? (
        <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-12 text-center space-y-4">
          <div className="h-10 w-10 border-3 border-brand-500/20 border-t-brand-500 rounded-full animate-spin mx-auto" />
          <h3 className="text-lg font-semibold text-white">Generating ATS Bullet Rewrites & Radar Map...</h3>
        </div>
      ) : enhanceData ? (
        <div className="space-y-6">
          {/* Top Section: Radar Chart + Free Certifications */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Skill Radar Chart */}
            <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
              <div className="flex items-center space-x-2 pb-2 border-b border-slate-800">
                <Radar className="h-4 w-4 text-brand-400" />
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">
                  Skill Coverage Radar (Candidate vs Requirement)
                </h3>
              </div>

              <div className="h-[300px] w-full flex items-center justify-center">
                {enhanceData.radar_data ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={enhanceData.radar_data}>
                      <PolarGrid stroke="#334155" />
                      <PolarAngleAxis dataKey="subject" stroke="#94a3b8" tick={{ fontSize: 11 }} />
                      <PolarRadiusAxis angle={30} domain={[0, 100]} stroke="#475569" tick={{ fontSize: 9 }} />
                      <RechartsRadar
                        name="Your Evidence Score"
                        dataKey="candidateScore"
                        stroke="#3353f5"
                        fill="#3353f5"
                        fillOpacity={0.4}
                      />
                      <RechartsRadar
                        name="Job Requirement"
                        dataKey="jobRequirement"
                        stroke="#10b981"
                        fill="#10b981"
                        fillOpacity={0.2}
                      />
                      <Legend wrapperStyle={{ fontSize: 12, paddingTop: 10 }} />
                    </RadarChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="text-xs text-slate-500">Radar data loading...</p>
                )}
              </div>
            </div>

            {/* Free Certifications */}
            <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
              <div className="flex items-center space-x-2 pb-2 border-b border-slate-800">
                <Award className="h-4 w-4 text-amber-400" />
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">
                  Recommended Free Certifications (Gap Fillers)
                </h3>
              </div>

              <div className="space-y-3">
                {enhanceData.certifications?.map((cert: any, idx: number) => (
                  <div
                    key={idx}
                    className="p-3.5 rounded-xl bg-slate-950 border border-slate-800/80 space-y-1.5"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <h4 className="text-xs font-bold text-white leading-tight">{cert.title}</h4>
                      <a
                        href={cert.url}
                        target="_blank"
                        rel="noreferrer"
                        className="p-1 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs shrink-0"
                      >
                        <ExternalLink className="h-3 w-3" />
                      </a>
                    </div>
                    <p className="text-[11px] text-slate-400">{cert.provider} • <span className="text-emerald-400 font-semibold">{cert.cost}</span></p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Bottom Section: ATS Bullet Rewrites */}
          <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
            <div className="flex items-center space-x-2 pb-3 border-b border-slate-800">
              <FileCheck2 className="h-4 w-4 text-emerald-400" />
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                ATS-Optimized Bullet Rewrites (Google XYZ Formula)
              </h3>
            </div>

            <div className="space-y-4">
              {enhanceData.bullet_suggestions?.map((item: any, idx: number) => (
                <div
                  key={idx}
                  className="p-4 rounded-xl bg-slate-950 border border-slate-800/90 space-y-3"
                >
                  <div className="space-y-1">
                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Original Resume Context</p>
                    <p className="text-xs text-slate-400 italic line-clamp-2">"{item.original}"</p>
                  </div>

                  <div className="space-y-1.5 p-3 rounded-lg bg-slate-900 border border-brand-500/30">
                    <div className="flex items-center justify-between">
                      <p className="text-[10px] font-bold text-emerald-400 uppercase tracking-wider flex items-center space-x-1">
                        <Sparkles className="h-3 w-3" />
                        <span>ATS High-Impact Rewrite</span>
                      </p>
                      <button
                        onClick={() => handleCopy(item.improved, idx)}
                        className="p-1 rounded bg-slate-800 text-slate-300 hover:text-white text-[10px] flex items-center space-x-1"
                      >
                        {copiedIdx === idx ? <Check className="h-3 w-3 text-emerald-400" /> : <Copy className="h-3 w-3" />}
                        <span>{copiedIdx === idx ? 'Copied' : 'Copy'}</span>
                      </button>
                    </div>
                    <p className="text-xs text-slate-100 font-medium leading-relaxed">
                      {item.improved}
                    </p>
                  </div>

                  <div className="flex flex-col sm:flex-row sm:items-center justify-between text-[11px] text-slate-400 gap-1">
                    <span className="font-mono text-brand-300">{item.target_keywords}</span>
                    <span className="text-slate-500">{item.impact_rationale}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Module G: Tailored Resume Version Generator */}
          <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-800">
              <div className="flex items-center space-x-2">
                <Sparkles className="h-4 w-4 text-brand-400" />
                <div>
                  <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                    Full Job-Tailored Resume Copy
                  </h3>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Creates a dedicated tailored copy for this job without overwriting your master profile data.
                  </p>
                </div>
              </div>

              <button
                onClick={handleGenerateTailoredResume}
                disabled={isTailoring || !selectedJobId}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-brand-600 to-indigo-600 hover:from-brand-500 hover:to-indigo-500 text-white text-xs font-semibold shadow-md shadow-brand-600/20 flex items-center space-x-2 disabled:opacity-50 transition-all"
              >
                {isTailoring ? (
                  <>
                    <div className="h-3.5 w-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    <span>Tailoring Copy...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="h-3.5 w-3.5" />
                    <span>Generate Tailored Copy for this Job</span>
                  </>
                )}
              </button>
            </div>

            {tailoredResume && (
              <div className="space-y-4 p-4 rounded-xl bg-slate-950 border border-brand-500/30">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-slate-800">
                  <div>
                    <span className="text-[10px] font-bold text-brand-400 uppercase tracking-wider">
                      Tailored Version ({tailoredResume.job_title} at {tailoredResume.job_company})
                    </span>
                    <p className="text-[11px] text-slate-400">
                      ID: {tailoredResume.tailor_id} • Created: {new Date(tailoredResume.created_at).toLocaleTimeString()}
                    </p>
                    <p className="mt-1 text-[11px] text-amber-300">Draft only: verify every claim against your actual experience before using it.</p>
                  </div>
                  <button
                    onClick={() => handleCopy(tailoredResume.full_tailored_text, 999)}
                    className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium flex items-center space-x-1.5 transition-all"
                  >
                    {copiedIdx === 999 ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
                    <span>{copiedIdx === 999 ? 'Copied Full Resume' : 'Copy Full Markdown'}</span>
                  </button>
                </div>

                <div className="space-y-3 text-xs">
                  <div>
                    <p className="text-[11px] font-bold text-slate-400 mb-1">Tailored Executive Summary</p>
                    <p className="text-slate-200 bg-slate-900 p-3 rounded-lg border border-slate-800">
                      {tailoredResume.tailored_summary}
                    </p>
                  </div>

                  <div>
                    <p className="text-[11px] font-bold text-slate-400 mb-1">Reordered &amp; Prioritized Skills</p>
                    <div className="flex flex-wrap gap-1.5">
                      {tailoredResume.reordered_skills?.map((sk: string, i: number) => (
                        <span key={i} className="px-2 py-0.5 rounded-md bg-brand-500/10 border border-brand-500/30 text-brand-300 text-[11px]">
                          {sk}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div>
                    <p className="text-[11px] font-bold text-slate-400 mb-1">Tailored Experience Bullets</p>
                    <div className="space-y-2">
                      {tailoredResume.tailored_bullets?.map((tb: any, i: number) => (
                        <div key={i} className="bg-slate-900 p-2.5 rounded-lg border border-slate-800">
                          <p className="font-semibold text-slate-300 text-[11px]">{tb.role} — {tb.company}</p>
                          <p className="text-slate-200 mt-1">{tb.tailored}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      ) : null}
    </div>
  )
}

