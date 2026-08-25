'use client'

import React, { useState, useEffect } from 'react'
import { 
  Map, 
  Sparkles, 
  Clock, 
  CheckCircle2, 
  ExternalLink, 
  PlayCircle, 
  Award, 
  Compass,
  ArrowRight,
  BookOpen
} from 'lucide-react'

interface RoadmapViewProps {
  profile: any
}

export const RoadmapView: React.FC<RoadmapViewProps> = ({ profile }) => {
  const [roadmap, setRoadmap] = useState<any>(null)
  const [isLoading, setIsLoading] = useState<boolean>(false)

  useEffect(() => {
    if (profile?.profile_id) {
      loadRoadmap()
    }
  }, [profile?.profile_id])

  const loadRoadmap = async () => {
    setIsLoading(true)
    try {
      const res = await fetch(`/api/roadmap/${profile.profile_id}`)
      if (res.ok) {
        const data = await res.json()
        setRoadmap(data)
      } else {
        // Generate new
        const genRes = await fetch('/api/roadmap/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ profile_id: profile.profile_id })
        })
        if (genRes.ok) {
          const genData = await genRes.json()
          setRoadmap(genData)
        }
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
        <Map className="h-8 w-8 text-slate-500 mx-auto" />
        <h3 className="text-base font-semibold text-slate-200">No Candidate Profile Found</h3>
        <p className="text-sm text-slate-400">Please upload a resume first to generate your adaptive career roadmap.</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-brand-950/80 to-slate-900 border border-brand-500/30 rounded-2xl p-6 sm:p-7 shadow-xl shadow-black/40">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1.5">
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-brand-500/10 text-brand-400 text-xs font-semibold uppercase tracking-wider">
              <Compass className="h-3.5 w-3.5" />
              <span>Primary Career Planning Artifact</span>
            </div>
            <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
              Adaptive Multi-Stage Career Roadmap
            </h2>
            <p className="text-xs text-slate-300 max-w-2xl">
              Prerequisite-sequenced progression from your current {profile.experience_summary} toward target mastery in <span className="text-brand-300 font-semibold">{profile.target_role || 'Software Engineering'}</span>.
            </p>
          </div>

          <button
            onClick={loadRoadmap}
            disabled={isLoading}
            className="px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold shadow-md shadow-brand-600/30 shrink-0 transition-all"
          >
            {isLoading ? 'Generating Roadmap...' : 'Regenerate Roadmap'}
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-12 text-center space-y-4">
          <div className="h-10 w-10 border-3 border-brand-500/20 border-t-brand-500 rounded-full animate-spin mx-auto" />
          <h3 className="text-lg font-semibold text-white">Synthesizing Adaptive Stages & Free Learning Resources...</h3>
          <p className="text-xs text-slate-400">Prioritizing Foundational skill gaps and sequencing freeCodeCamp/YouTube learning paths.</p>
        </div>
      ) : roadmap?.stages ? (
        <div className="space-y-6">
          {roadmap.stages.map((stage: any, sIdx: number) => {
            const isFirst = sIdx === 0
            return (
              <div
                key={stage.stage_number}
                className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 sm:p-7 shadow-lg space-y-5 relative overflow-hidden"
              >
                {/* Stage Header */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-4 border-b border-slate-800">
                  <div className="flex items-center space-x-3">
                    <div className={`h-8 w-8 rounded-xl flex items-center justify-center font-bold text-sm ${
                      isFirst ? 'bg-brand-600 text-white' : 'bg-slate-800 text-slate-300 border border-slate-700'
                    }`}>
                      {stage.stage_number}
                    </div>
                    <div>
                      <h3 className="text-base font-bold text-white">{stage.title}</h3>
                      <p className="text-xs text-brand-400 font-medium">{stage.focus_area}</p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-1.5 px-3 py-1 rounded-lg bg-slate-950 border border-slate-800 text-xs font-mono text-slate-300 self-start sm:self-auto">
                    <Clock className="h-3.5 w-3.5 text-slate-400" />
                    <span>~{stage.estimated_weeks} Weeks Duration</span>
                  </div>
                </div>

                {/* Stage Narrative */}
                <p className="text-xs text-slate-300 leading-relaxed italic bg-slate-950/60 p-3 rounded-xl border border-slate-800/80">
                  "{stage.stage_narrative}"
                </p>

                {/* Skills Grid */}
                <div className="space-y-3">
                  <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">
                    Target Skills & Free Verified Resources
                  </h4>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                    {stage.skills?.filter((skill: any) => {
                      const name = (skill.skill_name || '').toLowerCase()
                      return name && !['education', 'design', 'general', 'skills', 'experience', 'summary', 'requirements'].includes(name)
                    }).map((skill: any, skIdx: number) => (
                      <div
                        key={skIdx}
                        className="bg-slate-950 border border-slate-800/90 rounded-xl p-4 space-y-3"
                      >
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <span className="font-bold text-white text-sm">{skill.skill_name}</span>
                            <span className="text-[10px] px-2 py-0.5 rounded-md bg-slate-800 text-slate-300 font-mono">
                              Target: {skill.target_tier}
                            </span>
                          </div>
                          <span className="text-[11px] font-semibold text-amber-400">
                            {skill.priority}
                          </span>
                        </div>

                        <p className="text-xs text-slate-400">{skill.why_needed}</p>

                        {/* Resource links */}
                        <div className="space-y-1.5 pt-1 border-t border-slate-800/60">
                          {skill.resources?.map((res: any, rIdx: number) => (
                            <a
                              key={rIdx}
                              href={res.url}
                              target="_blank"
                              rel="noreferrer"
                              className="flex items-center justify-between p-2 rounded-lg bg-slate-900/90 hover:bg-slate-800/90 border border-slate-800 text-xs text-slate-200 group transition-all"
                            >
                              <div className="flex items-center space-x-2 truncate">
                                {res.type === 'YouTube' ? (
                                  <PlayCircle className="h-3.5 w-3.5 text-rose-400 shrink-0" />
                                ) : (
                                  <BookOpen className="h-3.5 w-3.5 text-brand-400 shrink-0" />
                                )}
                                <span className="truncate group-hover:text-brand-300">{res.title}</span>
                              </div>
                              <div className="flex items-center space-x-1 text-[11px] text-slate-400 shrink-0 ml-2">
                                <span>{res.duration}</span>
                                <ExternalLink className="h-3 w-3 opacity-60 group-hover:opacity-100" />
                              </div>
                            </a>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Milestone Project */}
                <div className="p-4 rounded-xl bg-slate-950 border border-emerald-500/20 space-y-1.5">
                  <div className="flex items-center space-x-2 text-xs font-bold text-emerald-400 uppercase tracking-wider">
                    <CheckCircle2 className="h-4 w-4" />
                    <span>Stage Milestone Verification Project</span>
                  </div>
                  <p className="text-xs text-slate-200 leading-relaxed">
                    {stage.milestone_project}
                  </p>
                </div>
              </div>
            )
          })}
        </div>
      ) : null}
    </div>
  )
}
