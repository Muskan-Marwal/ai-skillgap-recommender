'use client'

import React, { useState } from 'react'
import { X, SlidersHorizontal, RotateCcw, Sparkles } from 'lucide-react'

interface WeightSlidersDrawerProps {
  isOpen: boolean
  onClose: () => void
  weights: {
    skill_fit: number
    location_fit: number
    market_trend: number
    growth_potential: number
  }
  onUpdateWeights: (newWeights: any) => void
}

export const WeightSlidersDrawer: React.FC<WeightSlidersDrawerProps> = ({
  isOpen,
  onClose,
  weights,
  onUpdateWeights
}) => {
  const [localWeights, setLocalWeights] = useState(weights)

  if (!isOpen) return null

  const handleSliderChange = (key: string, val: number) => {
    setLocalWeights({
      ...localWeights,
      [key]: val / 100.0
    })
  }

  const handleReset = () => {
    const defaults = {
      skill_fit: 0.50,
      location_fit: 0.20,
      market_trend: 0.15,
      growth_potential: 0.15
    }
    setLocalWeights(defaults)
    onUpdateWeights(defaults)
  }

  const handleApply = () => {
    onUpdateWeights(localWeights)
    onClose()
  }

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-sm animate-in fade-in">
      <div className="bg-slate-900 border-l border-slate-800 w-full max-w-md h-full p-6 space-y-6 shadow-2xl flex flex-col justify-between overflow-y-auto">
        <div className="space-y-6">
          {/* Header */}
          <div className="flex items-center justify-between pb-4 border-b border-slate-800">
            <div className="flex items-center space-x-2">
              <SlidersHorizontal className="h-4 w-4 text-brand-400" />
              <h3 className="text-base font-bold text-white">Multi-Objective Ranking Weights</h3>
            </div>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg bg-slate-800 text-slate-400 hover:text-white"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          <p className="text-xs text-slate-400">
            Customize the relative importance of each dimension to dynamically re-rank your live scoped job matches in real time.
          </p>

          {/* Sliders */}
          <div className="space-y-5">
            {/* Skill Fit */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-white">Skill Overlap & Evidence Tier</span>
                <span className="font-mono text-brand-400 font-bold">
                  {(localWeights.skill_fit * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={localWeights.skill_fit * 100}
                onChange={(e) => handleSliderChange('skill_fit', parseFloat(e.target.value))}
                className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-brand-500"
              />
              <p className="text-[11px] text-slate-500">Weight given to Proven and Practiced required skills.</p>
            </div>

            {/* Location Fit */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-white">Location & Remote Preference</span>
                <span className="font-mono text-emerald-400 font-bold">
                  {(localWeights.location_fit * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={localWeights.location_fit * 100}
                onChange={(e) => handleSliderChange('location_fit', parseFloat(e.target.value))}
                className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500"
              />
              <p className="text-[11px] text-slate-500">Priority for remote or specific target metro postings.</p>
            </div>

            {/* Market Trend */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-white">Market Trend & High Demand</span>
                <span className="font-mono text-amber-400 font-bold">
                  {(localWeights.market_trend * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={localWeights.market_trend * 100}
                onChange={(e) => handleSliderChange('market_trend', parseFloat(e.target.value))}
                className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-amber-500"
              />
              <p className="text-[11px] text-slate-500">Boosts roles demanding modern tech (AI/ML, Cloud, Rust, etc.).</p>
            </div>

            {/* Growth Potential */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-white">Growth & Stretch Potential</span>
                <span className="font-mono text-indigo-400 font-bold">
                  {(localWeights.growth_potential * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={localWeights.growth_potential * 100}
                onChange={(e) => handleSliderChange('growth_potential', parseFloat(e.target.value))}
                className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500"
              />
              <p className="text-[11px] text-slate-500">Rewards stretch positions that foster career level-up.</p>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="pt-4 border-t border-slate-800 flex items-center space-x-3">
          <button
            onClick={handleReset}
            className="p-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 text-xs flex items-center space-x-1"
            title="Reset to Balanced Defaults"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span>Reset</span>
          </button>
          <button
            onClick={handleApply}
            className="flex-1 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold shadow-lg shadow-brand-600/30 flex items-center justify-center space-x-1.5"
          >
            <Sparkles className="h-3.5 w-3.5" />
            <span>Apply Weights & Re-Rank</span>
          </button>
        </div>
      </div>
    </div>
  )
}
