'use client'

import React, { useState, useEffect } from 'react'
import { History, Calendar, Award, CheckCircle2, AlertCircle, ArrowRight } from 'lucide-react'

interface HistoryViewProps {
  profile: any
  onLoadHistoricalRun: (results: any[], targetRole: string) => void
}

export const HistoryView: React.FC<HistoryViewProps> = ({ profile, onLoadHistoricalRun }) => {
  const [history, setHistory] = useState<any[]>([])
  const [isLoading, setIsLoading] = useState<boolean>(false)

  useEffect(() => {
    if (profile?.profile_id) {
      loadHistory()
    }
  }, [profile?.profile_id])

  const loadHistory = async () => {
    setIsLoading(true)
    try {
      const res = await fetch(`/api/profile/${profile.profile_id}/history`)
      if (res.ok) {
        const data = await res.json()
        setHistory(data.history || [])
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
        <History className="h-8 w-8 text-slate-500 mx-auto" />
        <h3 className="text-base font-semibold text-slate-200">No History Available</h3>
        <p className="text-sm text-slate-400">Upload a resume and perform match runs to track readiness trends over time.</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 sm:p-7 shadow-xl space-y-2">
        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-brand-500/10 text-brand-400 text-xs font-semibold uppercase tracking-wider">
          <History className="h-3.5 w-3.5" />
          <span>Historical Readiness Analytics</span>
        </div>
        <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
          Match History & Progression Trend
        </h2>
        <p className="text-xs text-slate-400">
          Review previous match runs for candidate <span className="text-white font-mono">{profile.profile_id}</span> across different target roles.
        </p>
      </div>

      {isLoading ? (
        <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-10 text-center text-xs text-slate-400 animate-pulse">
          Loading historical sessions...
        </div>
      ) : history.length > 0 ? (
        <div className="space-y-3">
          {history.map((item) => (
            <div
              key={item.id}
              className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:border-slate-700 transition-all"
            >
              <div className="space-y-1">
                <div className="flex items-center space-x-2">
                  <h3 className="text-sm font-bold text-white">{item.target_role}</h3>
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 font-mono">
                    Session #{item.id}
                  </span>
                </div>
                <p className="text-xs text-emerald-400 font-medium">{item.readiness_summary}</p>
                <p className="text-[11px] text-slate-500 flex items-center space-x-1.5 pt-0.5">
                  <Calendar className="h-3 w-3" />
                  <span>{new Date(item.match_timestamp).toLocaleString()}</span>
                </p>
              </div>

              <div className="flex items-center space-x-4 self-end sm:self-auto">
                <div className="text-right">
                  <div className="text-lg font-extrabold text-brand-400 font-mono">
                    {item.top_match_score}<span className="text-xs text-slate-400 font-normal">/100</span>
                  </div>
                  <span className="text-[10px] text-slate-500 uppercase">Top Fit Score</span>
                </div>

                {item.results && (
                  <button
                    onClick={() => onLoadHistoricalRun(item.results, item.target_role)}
                    className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 flex items-center space-x-1 transition-all"
                  >
                    <span>View Matches</span>
                    <ArrowRight className="h-3 w-3" />
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-8 text-center text-xs text-slate-400">
          No previous match sessions recorded yet. Run a search to save your first snapshot.
        </div>
      )}
    </div>
  )
}
