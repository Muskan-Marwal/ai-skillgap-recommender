'use client'

import React, { useState, useRef } from 'react'
import { 
  UploadCloud, 
  FileCode, 
  Sparkles, 
  CheckCircle2, 
  Edit3, 
  MapPin, 
  ArrowRight, 
  Award, 
  Clock, 
  Briefcase,
  AlertCircle,
  RefreshCw
} from 'lucide-react'

interface ResumeUploaderProps {
  onProfileCreated: (profile: any) => void
  onFindMatches: (targetRole: string, location?: string) => void
  currentProfile: any
  isLoading: boolean
  activeLocation?: string
  onLocationChange?: (loc: string) => void
}

export const ResumeUploader: React.FC<ResumeUploaderProps> = ({
  onProfileCreated,
  onFindMatches,
  currentProfile,
  isLoading,
  activeLocation,
  onLocationChange
}) => {
  const [file, setFile] = useState<File | null>(null)
  const [manualText, setManualText] = useState('')
  const [uploadMode, setUploadMode] = useState<'file' | 'text'>('file')
  const [inputRole, setInputRole] = useState('')
  const [locationPref, setLocationPref] = useState(activeLocation || 'Remote')
  const [isParsing, setIsParsing] = useState(false)
  const [editableRole, setEditableRole] = useState('')
  const [isEditingRole, setIsEditingRole] = useState(false)
  const [isChangingResume, setIsChangingResume] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFileDrop = (e: React.DragEvent) => {
    e.preventDefault()
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0])
    }
  }

  const handleParse = async () => {
    if (!file && !manualText.trim()) return

    setIsParsing(true)
    try {
      const formData = new FormData()
      if (file) {
        formData.append('file', file)
      } else {
        formData.append('resume_text', manualText)
      }
      if (inputRole.trim()) {
        formData.append('manual_role', inputRole.trim())
      }
      formData.append('location_pref', locationPref)
      // Re-upload: reuse existing profile_id so backend upserts (match history preserved)
      if (isChangingResume && currentProfile?.profile_id) {
        formData.append('profile_id', currentProfile.profile_id)
      }

      const res = await fetch('/api/resume/parse', {
        method: 'POST',
        body: formData
      })

      if (!res.ok) throw new Error('Failed to parse resume')
      const profile = await res.json()
      onProfileCreated(profile)
      setEditableRole(profile.target_role || profile.target_role_suggested || 'Software Engineer')
      if (profile.location_preference) {
        setLocationPref(profile.location_preference)
        if (onLocationChange) onLocationChange(profile.location_preference)
      }
      setIsChangingResume(false)
      setFile(null)
      setManualText('')
    } catch (err) {
      console.error(err)
      alert('Error parsing resume. Please try again or paste raw text.')
    } finally {
      setIsParsing(false)
    }
  }

  const handleConfirmRoleAndSearch = () => {
    const finalRole = editableRole.trim() || currentProfile?.target_role_suggested || 'Software Engineer'
    const finalLoc = locationPref || currentProfile?.location_preference || 'Remote'
    onFindMatches(finalRole, finalLoc)
  }

  return (
    <div className="w-full space-y-6">
      {/* Upload Box / Input Card */}
      {(!currentProfile || isChangingResume) ? (
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-xl shadow-black/40">
          <div className="max-w-2xl mx-auto text-center space-y-3 mb-6">
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-400 text-xs font-semibold uppercase tracking-wider">
              <Sparkles className="h-3.5 w-3.5" />
              <span>{isChangingResume ? 'Upload New Resume — Profile Will Be Updated' : 'Evidence-Weighted Profiling'}</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
              {isChangingResume ? 'Upload a Different Resume' : 'Analyze your skill gap. Land your next role.'}
            </h1>
            <p className="text-slate-400 text-sm">
              {isChangingResume
                ? 'Your existing match history will be preserved. Only your profile skills and evidence will be updated.'
                : 'Upload your resume once. We extract evidence-weighted proficiency tiers from your real project history and match you against live scoped jobs.'}
            </p>
            {isChangingResume && (
              <button
                onClick={() => { setIsChangingResume(false); setFile(null); setManualText('') }}
                className="text-xs text-slate-400 underline hover:text-slate-200 transition-colors"
              >
                ← Cancel, keep existing resume
              </button>
            )}
          </div>

          {/* Target Role & Location Input */}
          <div className="max-w-xl mx-auto grid grid-cols-1 sm:grid-cols-3 gap-3 mb-6">
            <div className="sm:col-span-2">
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Target Role (Optional — we can infer it)
              </label>
              <input
                type="text"
                value={inputRole}
                onChange={(e) => setInputRole(e.target.value)}
                placeholder="e.g. Senior Backend Engineer"
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Location Preference
              </label>
              <select
                value={locationPref}
                onChange={(e) => {
                  setLocationPref(e.target.value)
                  if (onLocationChange) onLocationChange(e.target.value)
                }}
                className="w-full px-3 py-2.5 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-100 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all"
              >
                <option value="Remote">Remote Only</option>
                <option value="San Francisco, CA">San Francisco (US)</option>
                <option value="New York, NY">New York (US)</option>
                <option value="Austin, TX">Austin (US)</option>
                <option value="London, UK">London (UK)</option>
                <option value="Berlin, Germany">Berlin (EU)</option>
              </select>
            </div>
          </div>

          {/* Toggle between File Upload and Text Paste */}
          <div className="flex justify-center mb-4">
            <div className="inline-flex p-1 rounded-xl bg-slate-950 border border-slate-800">
              <button
                onClick={() => setUploadMode('file')}
                className={`px-4 py-1.5 rounded-lg text-xs font-medium transition-all ${
                  uploadMode === 'file' ? 'bg-brand-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                Upload PDF / DOCX
              </button>
              <button
                onClick={() => setUploadMode('text')}
                className={`px-4 py-1.5 rounded-lg text-xs font-medium transition-all ${
                  uploadMode === 'text' ? 'bg-brand-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                Paste Resume Text
              </button>
            </div>
          </div>

          {/* Upload Area */}
          <div className="max-w-xl mx-auto">
            {uploadMode === 'file' ? (
              <div
                onDragOver={(e) => e.preventDefault()}
                onDrop={handleFileDrop}
                onClick={() => fileInputRef.current?.click()}
                className={`border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-all ${
                  file
                    ? 'border-brand-500 bg-brand-500/5'
                    : 'border-slate-700 hover:border-slate-600 bg-slate-950/60'
                }`}
              >
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={(e) => e.target.files && setFile(e.target.files[0])}
                  accept=".pdf,.docx,.doc,.txt"
                  className="hidden"
                />
                <div className="h-12 w-12 rounded-2xl bg-brand-600/20 text-brand-400 flex items-center justify-center mx-auto mb-3">
                  <UploadCloud className="h-6 w-6" />
                </div>
                {file ? (
                  <div>
                    <p className="text-sm font-semibold text-white">{file.name}</p>
                    <p className="text-xs text-slate-400 mt-1">{(file.size / 1024).toFixed(1)} KB — Click to change</p>
                  </div>
                ) : (
                  <div>
                    <p className="text-sm font-medium text-slate-200">
                      Drag &amp; drop your resume file or <span className="text-brand-400 underline">browse</span>
                    </p>
                    <p className="text-xs text-slate-500 mt-1">Supports PDF, DOCX, TXT</p>
                  </div>
                )}
              </div>
            ) : (
              <div>
                <textarea
                  rows={6}
                  value={manualText}
                  onChange={(e) => setManualText(e.target.value)}
                  placeholder="Paste your full resume text here..."
                  className="w-full p-3.5 rounded-2xl bg-slate-950 border border-slate-700/80 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all font-mono text-xs"
                />
              </div>
            )}

            <button
              onClick={handleParse}
              disabled={isParsing || (!file && !manualText.trim())}
              className="mt-5 w-full py-3 px-4 rounded-xl bg-gradient-to-r from-brand-600 to-indigo-600 hover:from-brand-500 hover:to-indigo-500 text-white text-sm font-semibold shadow-lg shadow-brand-600/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center space-x-2"
            >
              {isParsing ? (
                <>
                  <div className="h-4 w-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Extracting Evidence &amp; ESCO Skills...</span>
                </>
              ) : (
                <>
                  <Sparkles className="h-4 w-4" />
                  <span>{isChangingResume ? 'Update Profile with New Resume' : 'Parse Resume & Generate Evidence Profile'}</span>
                </>
              )}
            </button>
          </div>
        </div>
      ) : (
        /* Parsed Profile Header & Role Confirmation Card */
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 sm:p-7 shadow-xl shadow-black/40 space-y-6">
          {/* Top Row: Candidate details + Inferred Role Confirmation */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-5 border-b border-slate-800">
            <div>
              <div className="flex items-center space-x-3">
                <h2 className="text-xl sm:text-2xl font-bold text-white">{currentProfile.name}</h2>
                <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-300 text-xs font-mono">
                  {currentProfile.profile_id}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1 flex items-center space-x-3">
                <span>{currentProfile.experience_summary}</span>
                <span>•</span>
                <span className="flex items-center space-x-1 text-brand-300 font-medium">
                  <MapPin className="h-3 w-3" />
                  <span>{locationPref || currentProfile.location_preference || 'Remote'}</span>
                </span>
              </p>
            </div>

            <div className="flex items-center gap-3 flex-wrap">
              {/* Change Resume Button */}
              <button
                onClick={() => setIsChangingResume(true)}
                className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 hover:border-slate-600 transition-all"
                title="Upload a different resume — your match history will be preserved"
              >
                <RefreshCw className="h-3.5 w-3.5 text-slate-400" />
                <span>Change Resume</span>
              </button>

              {/* Global Location Selector Dropdown */}
              <div className="bg-slate-950 px-3 py-2 rounded-xl border border-slate-700/80 flex items-center space-x-2">
                <MapPin className="h-3.5 w-3.5 text-brand-400 shrink-0" />
                <select
                  value={locationPref}
                  onChange={(e) => {
                    setLocationPref(e.target.value)
                    if (onLocationChange) onLocationChange(e.target.value)
                  }}
                  className="bg-transparent text-xs text-slate-200 font-medium focus:outline-none cursor-pointer"
                  title="Global Location Scope"
                >
                  <option value="Remote" className="bg-slate-900 text-white">Remote (Global)</option>
                  <option value="San Francisco, CA" className="bg-slate-900 text-white">San Francisco (US)</option>
                  <option value="New York, NY" className="bg-slate-900 text-white">New York (US)</option>
                  <option value="Austin, TX" className="bg-slate-900 text-white">Austin (US)</option>
                  <option value="London, UK" className="bg-slate-900 text-white">London (UK)</option>
                  <option value="Berlin, Germany" className="bg-slate-900 text-white">Berlin (EU)</option>
                </select>
              </div>

              {/* Inferred Target Role Suggestion & Editable Confirmation */}
              <div className="bg-slate-950 p-3 rounded-xl border border-brand-500/30 flex items-center justify-between space-x-3">
                <div className="flex items-center space-x-2.5">
                  <Briefcase className="h-4 w-4 text-brand-400 shrink-0" />
                  <div>
                    <p className="text-[11px] font-medium text-slate-400">Target Role</p>
                    {isEditingRole ? (
                      <input
                        type="text"
                        value={editableRole}
                        onChange={(e) => setEditableRole(e.target.value)}
                        className="bg-slate-900 border border-slate-700 px-2 py-0.5 rounded text-sm text-white focus:outline-none focus:border-brand-500"
                        autoFocus
                      />
                    ) : (
                      <p className="text-sm font-semibold text-white">
                        {editableRole || currentProfile.target_role || currentProfile.target_role_suggested}
                      </p>
                    )}
                  </div>
                </div>

                <div className="flex items-center space-x-1.5">
                  <button
                    onClick={() => setIsEditingRole(!isEditingRole)}
                    className="p-1.5 rounded-lg bg-slate-900 text-slate-400 hover:text-white border border-slate-800 text-xs"
                    title="Edit Target Role"
                  >
                    <Edit3 className="h-3.5 w-3.5" />
                  </button>
                  <button
                    onClick={handleConfirmRoleAndSearch}
                    disabled={isLoading}
                    className="px-3 py-1.5 rounded-lg bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold shadow-md shadow-brand-600/20 flex items-center space-x-1 transition-all"
                  >
                    <span>Fetch Scoped Jobs</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Evidence-Weighted Skills Section */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-slate-200 flex items-center space-x-2">
                <Award className="h-4 w-4 text-brand-400" />
                <span>Extracted Evidence-Weighted Skill Tiers</span>
              </h3>
              <div className="flex items-center space-x-3 text-[11px]">
                <span className="flex items-center space-x-1">
                  <span className="h-2 w-2 rounded-full bg-ready" />
                  <span className="text-slate-400">Proven (≥3 yrs / multi-role)</span>
                </span>
                <span className="flex items-center space-x-1">
                  <span className="h-2 w-2 rounded-full bg-developing" />
                  <span className="text-slate-400">Practiced (1-3 yrs)</span>
                </span>
                <span className="flex items-center space-x-1">
                  <span className="h-2 w-2 rounded-full bg-slate-500" />
                  <span className="text-slate-400">Foundational (&lt;1 yr)</span>
                </span>
              </div>
            </div>

            <div className="flex flex-wrap gap-2">
              {currentProfile.skills?.map((s: any, idx: number) => {
                const isProven = s.tier === 'Proven'
                const isPracticed = s.tier === 'Practiced'
                return (
                  <div
                    key={idx}
                    className={`group relative px-3 py-1.5 rounded-xl border text-xs font-medium cursor-default transition-all ${
                      isProven
                        ? 'bg-ready-light/10 text-emerald-300 border-ready/40'
                        : isPracticed
                        ? 'bg-developing-light/10 text-amber-300 border-developing/40'
                        : 'bg-slate-800/60 text-slate-300 border-slate-700/60'
                    }`}
                  >
                    <div className="flex items-center space-x-1.5">
                      <span className={`h-1.5 w-1.5 rounded-full ${isProven ? 'bg-ready' : isPracticed ? 'bg-developing' : 'bg-slate-400'}`} />
                      <span>{s.name}</span>
                      <span className="text-[10px] opacity-70 font-mono">({s.years_experience}y)</span>
                    </div>

                    {/* Tooltip with full evidence string */}
                    <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 hidden group-hover:block z-20 w-64 p-2 rounded-lg bg-slate-950 border border-slate-700 text-[11px] text-slate-200 shadow-xl pointer-events-none">
                      <p className="font-semibold text-brand-300">{s.name} — {s.tier}</p>
                      <p className="text-slate-400 mt-0.5">{s.evidence_str}</p>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
