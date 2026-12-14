import React, { useState, useEffect } from 'react'
import {
  User,
  Save,
  Edit3,
  MapPin,
  Briefcase,
  GraduationCap,
  Award,
  Clock,
  CheckCircle2,
  X,
  Heart,
  ExternalLink,
  Send,
  Sparkles,
  Trash2,
  FileText,
  Plus,
  AlertTriangle,
  ChevronDown
} from 'lucide-react'

interface ProfileViewProps {
  profile: any
  onProfileUpdated: (profile: any) => void
  onDeleteProfile?: (pid: string) => void
  onToggleJobAction?: (job: any, readiness: string, actionType: 'save' | 'apply') => void
}

export const ProfileView: React.FC<ProfileViewProps> = ({
  profile,
  onProfileUpdated,
  onDeleteProfile,
  onToggleJobAction
}) => {
  const [displayName, setDisplayName] = useState('')
  const [targetRole, setTargetRole] = useState('')
  const [locationPref, setLocationPref] = useState('')
  const [experienceSummary, setExperienceSummary] = useState('')
  const [education, setEducation] = useState<string[]>([])
  const [newEducation, setNewEducation] = useState('')
  const [skills, setSkills] = useState<any[]>([])
  const [newSkillName, setNewSkillName] = useState('')
  const [newSkillTier, setNewSkillTier] = useState('Practiced')
  const [isSaving, setIsSaving] = useState(false)
  const [saveStatus, setSaveStatus] = useState<'idle' | 'saved' | 'error'>('idle')
  const [isEditingName, setIsEditingName] = useState(false)
  const [isEditingRole, setIsEditingRole] = useState(false)
  const [isEditingLocation, setIsEditingLocation] = useState(false)
  const [isEditingSummary, setIsEditingSummary] = useState(false)
  const [isShowResumeText, setIsShowResumeText] = useState(false)
  const [isDeletingProfile, setIsDeletingProfile] = useState(false)

  useEffect(() => {
    if (profile) {
      setDisplayName(profile.name || 'Anonymous Candidate')
      setTargetRole(profile.target_role || profile.target_role_suggested || '')
      setLocationPref(profile.location_preference || 'Remote')
      setExperienceSummary(profile.experience_summary || '')
      setEducation(profile.education || [])
      setSkills(profile.skills || [])
    }
  }, [profile])

  if (!profile) {
    return (
      <div className="text-center py-16">
        <User className="h-12 w-12 text-slate-600 mx-auto mb-4" />
        <p className="text-slate-400 text-sm">Upload a resume first to create your profile.</p>
      </div>
    )
  }

  const handleSave = async () => {
    setIsSaving(true)
    setSaveStatus('idle')
    try {
      const updatedProfile = {
        ...profile,
        name: displayName.trim() || profile.name,
        target_role: targetRole.trim() || profile.target_role,
        location_preference: locationPref.trim() || profile.location_preference,
        experience_summary: experienceSummary.trim() || profile.experience_summary,
        education: education,
        skills: skills
      }

      const res = await fetch('/api/profile/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updatedProfile)
      })

      if (!res.ok) throw new Error('Failed to save profile')
      const saved = await res.json()
      onProfileUpdated(saved)
      setSaveStatus('saved')
      setIsEditingName(false)
      setIsEditingRole(false)
      setIsEditingLocation(false)
      setIsEditingSummary(false)
      setTimeout(() => setSaveStatus('idle'), 3000)
    } catch (err) {
      console.error(err)
      setSaveStatus('error')
    } finally {
      setIsSaving(false)
    }
  }

  const handleClearResume = async () => {
    if (!confirm('Are you sure you want to clear the uploaded resume and extracted skills for this profile?')) return
    try {
      const res = await fetch(`/api/profile/${profile.profile_id}/clear-resume`, {
        method: 'POST'
      })
      if (res.ok) {
        const updated = await res.json()
        onProfileUpdated(updated)
      }
    } catch (err) {
      console.error(err)
    }
  }

  const handleDeleteProfile = async () => {
    if (!confirm(`Are you sure you want to permanently delete profile "${profile.name}"?`)) return
    setIsDeletingProfile(true)
    try {
      const res = await fetch(`/api/profile/${profile.profile_id}`, {
        method: 'DELETE'
      })
      if (res.ok) {
        if (onDeleteProfile) {
          onDeleteProfile(profile.profile_id)
        }
      }
    } catch (err) {
      console.error(err)
    } finally {
      setIsDeletingProfile(false)
    }
  }

  const addSkill = () => {
    if (!newSkillName.trim()) return
    const newSkill = {
      name: newSkillName.trim(),
      normalized_name: newSkillName.trim(),
      tier: newSkillTier,
      years_experience: 1.0,
      roles_count: 1,
      recency_score: 1.0,
      evidence_str: `${newSkillTier} — Added manually in Profile`,
      source_contexts: ['Profile Edit']
    }
    const updatedSkills = [...skills, newSkill]
    setSkills(updatedSkills)
    setNewSkillName('')
  }

  const removeSkill = (idx: number) => {
    setSkills(skills.filter((_, i) => i !== idx))
  }

  const updateSkillTier = (idx: number, tier: string) => {
    const updated = [...skills]
    updated[idx] = {
      ...updated[idx],
      tier: tier,
      evidence_str: `${tier} — Updated in Profile`
    }
    setSkills(updated)
  }

  const addEducation = () => {
    if (newEducation.trim()) {
      setEducation([...education, newEducation.trim()])
      setNewEducation('')
    }
  }

  const removeEducation = (idx: number) => {
    setEducation(education.filter((_, i) => i !== idx))
  }

  const tierColor = (tier: string) => {
    if (tier === 'Proven') return 'bg-ready-light/10 text-emerald-300 border-ready/40'
    if (tier === 'Practiced') return 'bg-developing-light/10 text-amber-300 border-developing/40'
    return 'bg-slate-800/60 text-slate-300 border-slate-700/60'
  }

  const tierDot = (tier: string) => {
    if (tier === 'Proven') return 'bg-ready'
    if (tier === 'Practiced') return 'bg-developing'
    return 'bg-slate-400'
  }

  return (
    <div className="space-y-6">
      {/* Header Card */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-xl shadow-black/40">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="h-10 w-10 rounded-xl bg-brand-600/20 text-brand-400 flex items-center justify-center">
              <User className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">My Profile</h2>
              <p className="text-xs text-slate-500 font-mono">{profile.profile_id}</p>
              {profile.screening?.status === 'completed' && <span className={`mt-1 inline-flex rounded-full border px-2 py-0.5 text-[11px] font-medium ${profile.screening.dev_bypass ? 'border-amber-700 bg-amber-950/60 text-amber-300' : 'border-emerald-800 bg-emerald-950/60 text-emerald-300'}`}>{profile.screening.dev_bypass ? 'Dev bypass · not screened' : 'Resume screened'}</span>}
            </div>
          </div>

          <button
            onClick={handleSave}
            disabled={isSaving}
            className="flex items-center space-x-2 px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-sm font-semibold shadow-md shadow-brand-600/20 transition-all disabled:opacity-50"
          >
            {isSaving ? (
              <div className="h-4 w-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            ) : saveStatus === 'saved' ? (
              <CheckCircle2 className="h-4 w-4" />
            ) : (
              <Save className="h-4 w-4" />
            )}
            <span>{isSaving ? 'Saving...' : saveStatus === 'saved' ? 'Saved!' : 'Save Changes'}</span>
          </button>
        </div>

        {saveStatus === 'error' && (
          <div className="mb-4 px-3 py-2 rounded-lg bg-red-900/30 border border-red-700/40 text-red-300 text-xs">
            Failed to save. Please try again.
          </div>
        )}

        {/* Editable Fields Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {/* Display Name */}
          <div className="space-y-1.5">
            <label className="flex items-center space-x-1.5 text-xs font-medium text-slate-400">
              <User className="h-3.5 w-3.5" />
              <span>Display Name</span>
              <button onClick={() => setIsEditingName(!isEditingName)} className="ml-auto p-0.5 rounded hover:bg-slate-800">
                <Edit3 className="h-3 w-3 text-slate-500" />
              </button>
            </label>
            {isEditingName ? (
              <input
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-100 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all"
                autoFocus
              />
            ) : (
              <p className="text-sm font-semibold text-white px-3 py-2">{displayName}</p>
            )}
          </div>

          {/* Target Role */}
          <div className="space-y-1.5">
            <label className="flex items-center space-x-1.5 text-xs font-medium text-slate-400">
              <Briefcase className="h-3.5 w-3.5" />
              <span>Target Role</span>
              <button onClick={() => setIsEditingRole(!isEditingRole)} className="ml-auto p-0.5 rounded hover:bg-slate-800">
                <Edit3 className="h-3 w-3 text-slate-500" />
              </button>
            </label>
            {isEditingRole ? (
              <input
                type="text"
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-100 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all"
                autoFocus
              />
            ) : (
              <p className="text-sm font-semibold text-white px-3 py-2">{targetRole || 'Not set'}</p>
            )}
          </div>

          {/* Location Preference */}
          <div className="space-y-1.5">
            <label className="flex items-center space-x-1.5 text-xs font-medium text-slate-400">
              <MapPin className="h-3.5 w-3.5" />
              <span>Location Preference</span>
              <button onClick={() => setIsEditingLocation(!isEditingLocation)} className="ml-auto p-0.5 rounded hover:bg-slate-800">
                <Edit3 className="h-3 w-3 text-slate-500" />
              </button>
            </label>
            {isEditingLocation ? (
              <select
                value={locationPref}
                onChange={(e) => setLocationPref(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-100 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all"
              >
                <option value="Remote">Remote Only</option>
                <option value="Hybrid / Remote">Hybrid / Remote</option>
                <option value="San Francisco, CA">San Francisco</option>
                <option value="New York, NY">New York</option>
                <option value="Austin, TX">Austin</option>
                <option value="London, UK">London</option>
              </select>
            ) : (
              <p className="text-sm font-semibold text-white px-3 py-2">{locationPref || 'Remote'}</p>
            )}
          </div>

          {/* Total Experience */}
          <div className="space-y-1.5">
            <label className="flex items-center space-x-1.5 text-xs font-medium text-slate-400">
              <Clock className="h-3.5 w-3.5" />
              <span>Total Experience</span>
            </label>
            <p className="text-sm font-semibold text-white px-3 py-2">
              {profile.total_years_experience ? `${profile.total_years_experience} years` : 'N/A'}
            </p>
          </div>
        </div>

        {/* Experience Summary */}
        <div className="mt-5 space-y-1.5">
          <label className="flex items-center space-x-1.5 text-xs font-medium text-slate-400">
            <Briefcase className="h-3.5 w-3.5" />
            <span>Experience Summary</span>
            <button onClick={() => setIsEditingSummary(!isEditingSummary)} className="ml-auto p-0.5 rounded hover:bg-slate-800">
              <Edit3 className="h-3 w-3 text-slate-500" />
            </button>
          </label>
          {isEditingSummary ? (
            <textarea
              value={experienceSummary}
              onChange={(e) => setExperienceSummary(e.target.value)}
              rows={3}
              className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-100 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all"
              autoFocus
            />
          ) : (
            <p className="text-sm text-slate-300 px-3 py-2">{experienceSummary || 'No summary available.'}</p>
          )}
        </div>
      </div>

      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl shadow-black/40">
        <h3 className="text-lg font-bold text-white">Resume details</h3>
        <p className="mt-1 text-xs text-slate-500">Parsed resume claims are stored for screening and matching. Project work is kept separate from industry employment.</p>
        <div className="mt-4 grid gap-4 text-sm sm:grid-cols-2">
          {profile.email && <p><span className="text-slate-500">Email</span><br />{profile.email}</p>}
          {profile.phone && <p><span className="text-slate-500">Phone</span><br />{profile.phone}</p>}
          {profile.github_url && <p><span className="text-slate-500">GitHub</span><br /><a className="text-cyan-300" href={profile.github_url.startsWith('http') ? profile.github_url : `https://${profile.github_url}`} target="_blank" rel="noreferrer">{profile.github_url}</a></p>}
          {profile.linkedin_url && <p><span className="text-slate-500">LinkedIn</span><br /><a className="text-cyan-300" href={profile.linkedin_url.startsWith('http') ? profile.linkedin_url : `https://${profile.linkedin_url}`} target="_blank" rel="noreferrer">{profile.linkedin_url}</a></p>}
          {profile.professional_summary && <p className="sm:col-span-2"><span className="text-slate-500">Professional summary</span><br />{profile.professional_summary}</p>}
          {profile.experiences?.length > 0 && <div className="sm:col-span-2"><p className="text-slate-500">Industry employment</p>{profile.experiences.map((item: any, i: number) => <p key={i} className="mt-1 text-slate-200">{item.title} · {item.company} · {item.years} years</p>)}</div>}
          {profile.projects?.length > 0 && <div className="sm:col-span-2"><p className="text-slate-500">Projects (not industry experience)</p>{profile.projects.map((item: any, i: number) => <p key={i} className="mt-1 text-slate-200">{item.title}{item.description ? ` — ${item.description}` : ''}</p>)}</div>}
          {profile.certifications?.length > 0 && <p><span className="text-slate-500">Certifications</span><br />{profile.certifications.join(' · ')}</p>}
          {profile.achievements?.length > 0 && <p><span className="text-slate-500">Achievements</span><br />{profile.achievements.join(' · ')}</p>}
          {profile.parsing_warnings?.length > 0 && <p className="text-amber-300 sm:col-span-2">Parser notes: {profile.parsing_warnings.join(' ')}</p>}
        </div>
      </div>

      {profile.screening?.status === 'completed' && <div className={`bg-slate-900/90 rounded-2xl p-6 shadow-xl shadow-black/40 ${profile.screening.dev_bypass ? 'border border-amber-800' : 'border border-emerald-900'}`}>
        <div className="flex items-center gap-2"><CheckCircle2 className={`h-5 w-5 ${profile.screening.dev_bypass ? 'text-amber-400' : 'text-emerald-400'}`} /><h3 className="text-lg font-bold text-white">Resume Screening</h3><span className={`rounded-full px-2.5 py-1 text-xs ${profile.screening.dev_bypass ? 'bg-amber-950 text-amber-300' : 'bg-emerald-950 text-emerald-300'}`}>{profile.screening.dev_bypass ? 'Dev bypass · not screened' : 'Completed'}</span></div>
        <p className="mt-2 text-xs text-slate-500">{profile.screening.dev_bypass ? 'No answers were evaluated. This local development bypass does not verify the candidate.' : 'Self-attested completion; this does not independently verify identity or resume claims.'}</p>
        <div className="mt-4 space-y-4">{profile.screening.answers.map((item: any) => {
          const question = profile.screening.questions.find((q: any) => q.question_id === item.question_id)
          return <article key={item.question_id} className="rounded-xl border border-slate-800 bg-slate-950/70 p-4">
            <p className="text-xs uppercase tracking-wide text-cyan-400">{question?.category || 'Question'}</p>
            <h4 className="mt-1 font-medium text-white">{question?.prompt || item.question_id}</h4>
            <p className={`mt-2 text-xs ${item.accepted ? 'text-emerald-300' : 'text-rose-300'}`}>{item.accepted ? 'AI review accepted' : 'AI review did not pass'} · {item.review_score}/100</p>
            {question?.resume_item && <p className="mt-2 whitespace-pre-wrap text-xs text-slate-400">Resume detail: {question.resume_item}</p>}
            <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-200">{item.answer}</p>
            {item.review_summary && <p className="mt-2 text-sm text-slate-300">{item.review_summary}</p>}
            {item.review_concerns?.length > 0 && <p className="mt-2 text-xs text-amber-300">Reviewer flags: {item.review_concerns.join(' · ')}</p>}
            <p className="mt-3 text-xs text-slate-500">{Math.round(item.elapsed_seconds)}s · {item.elapsed_seconds > 0 ? Math.round(item.answer.trim().split(/\s+/).length / (item.elapsed_seconds / 60)) : 0} words/min · {item.keystrokes} key events · {item.backspace_count} backspaces · {item.paste_attempts} blocked clipboard actions · {item.focus_loss_count} tab changes</p>
            {item.writing_observations?.length > 0 && <p className="mt-2 text-xs text-amber-300">Possible writing flags for reviewer context only: {item.writing_observations.join(' · ')}</p>}
          </article>
        })}</div>
      </div>}

      {/* Education Section */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl shadow-black/40">
        <h3 className="text-sm font-semibold text-slate-200 flex items-center space-x-2 mb-4">
          <GraduationCap className="h-4 w-4 text-brand-400" />
          <span>Education</span>
        </h3>

        <div className="space-y-2 mb-3">
          {education.length === 0 ? (
            <p className="text-xs text-slate-500">No education entries yet.</p>
          ) : (
            education.map((edu, idx) => (
              <div key={idx} className="flex items-center justify-between px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-sm text-slate-200">
                <span>{edu}</span>
                <button onClick={() => removeEducation(idx)} className="p-1 rounded hover:bg-slate-800 text-slate-500 hover:text-red-400">
                  <X className="h-3 w-3" />
                </button>
              </div>
            ))
          )}
        </div>

        <div className="flex items-center space-x-2">
          <input
            type="text"
            value={newEducation}
            onChange={(e) => setNewEducation(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && addEducation()}
            placeholder="Add education (e.g. B.S. Computer Science, MIT)"
            className="flex-1 px-3 py-2 rounded-xl bg-slate-950 border border-slate-700/80 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all"
          />
          <button
            onClick={addEducation}
            disabled={!newEducation.trim()}
            className="px-3 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold disabled:opacity-50 transition-all"
          >
            Add
          </button>
        </div>
      </div>

      {/* Resume View & Actions Section (Module B) */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl shadow-black/40 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-200 flex items-center space-x-2">
            <FileText className="h-4 w-4 text-[#2FB6D9]" />
            <span>Resume & Evidence Extraction</span>
          </h3>
          <div className="flex items-center space-x-2">
            {profile.raw_resume_text && (
              <button
                onClick={() => setIsShowResumeText(!isShowResumeText)}
                className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs flex items-center space-x-1 transition-colors"
              >
                <span>{isShowResumeText ? 'Hide Resume Text' : 'View Extracted Text'}</span>
                <ChevronDown className={`h-3 w-3 transition-transform ${isShowResumeText ? 'rotate-180' : ''}`} />
              </button>
            )}
            <button
              onClick={handleClearResume}
              className="px-2.5 py-1 rounded-lg bg-red-950/40 border border-red-800/40 text-red-400 hover:bg-red-900/40 text-xs flex items-center space-x-1 transition-colors"
              title="Clear resume text and extracted skills"
            >
              <Trash2 className="h-3 w-3" />
              <span>Reset Resume</span>
            </button>
          </div>
        </div>

        {isShowResumeText && profile.raw_resume_text && (
          <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 max-h-60 overflow-y-auto text-xs text-slate-300 font-mono whitespace-pre-wrap leading-relaxed">
            {profile.raw_resume_text}
          </div>
        )}

        <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 flex items-center justify-between text-xs text-slate-400">
          <div className="flex items-center space-x-2">
            <Sparkles className="h-4 w-4 text-[#2FB6D9]" />
            <span>
              {skills.length} skills extracted with evidence tiers ({skills.filter((s) => s.tier === 'Proven').length} Proven, {skills.filter((s) => s.tier === 'Practiced').length} Practiced)
            </span>
          </div>
          <span className="text-[11px] text-slate-500 font-mono">Last updated: {new Date(profile.updated_at || profile.created_at).toLocaleDateString()}</span>
        </div>
      </div>

      {/* Skills & Tiers Section with Edit & Delete */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl shadow-black/40 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-200 flex items-center space-x-2">
            <Award className="h-4 w-4 text-[#2FB6D9]" />
            <span>Extracted Skills & Proficiency Tiers</span>
          </h3>
          <div className="flex items-center space-x-3 text-[11px]">
            <span className="flex items-center space-x-1">
              <span className="h-2 w-2 rounded-full bg-ready" />
              <span className="text-slate-400">Proven</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="h-2 w-2 rounded-full bg-developing" />
              <span className="text-slate-400">Practiced</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="h-2 w-2 rounded-full bg-slate-500" />
              <span className="text-slate-400">Foundational</span>
            </span>
          </div>
        </div>

        {skills.length > 0 ? (
          <div className="flex flex-wrap gap-2">
            {skills.map((s: any, idx: number) => (
              <div
                key={idx}
                className={`group relative pl-3 pr-2 py-1.5 rounded-xl border text-xs font-medium flex items-center space-x-2 transition-all ${tierColor(s.tier)}`}
              >
                <span className={`h-1.5 w-1.5 rounded-full ${tierDot(s.tier)}`} />
                <span>{s.name}</span>
                <span className="text-[10px] opacity-70 font-mono">({s.years_experience || 1}y)</span>

                {/* Tier Switcher inside tag */}
                <select
                  value={s.tier}
                  onChange={(e) => updateSkillTier(idx, e.target.value)}
                  className="bg-transparent text-[10px] border-none text-slate-400 hover:text-white cursor-pointer focus:outline-none"
                  title="Change tier"
                >
                  <option value="Proven" className="bg-slate-900 text-emerald-300">Proven</option>
                  <option value="Practiced" className="bg-slate-900 text-amber-300">Practiced</option>
                  <option value="Foundational" className="bg-slate-900 text-slate-300">Foundational</option>
                </select>

                <button
                  onClick={() => removeSkill(idx)}
                  className="text-slate-500 hover:text-red-400 p-0.5 rounded transition-colors"
                  title="Delete skill"
                >
                  <X className="h-3 w-3" />
                </button>

                {/* Tooltip */}
                <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 hidden group-hover:block z-20 w-64 p-2 rounded-lg bg-slate-950 border border-slate-700 text-[11px] text-slate-200 shadow-xl pointer-events-none">
                  <p className="font-semibold text-brand-300">{s.name} — {s.tier}</p>
                  <p className="text-slate-400 mt-0.5">{s.evidence_str}</p>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-500">No skills extracted yet. Upload a resume or add skills below.</p>
        )}

        {/* Add New Skill Input */}
        <div className="flex items-center space-x-2 pt-2 border-t border-slate-800/80">
          <input
            type="text"
            placeholder="Add new skill (e.g. Docker, Python, FastAPI)"
            value={newSkillName}
            onChange={(e) => setNewSkillName(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && addSkill()}
            className="flex-1 px-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-[#2FB6D9]"
          />
          <select
            value={newSkillTier}
            onChange={(e) => setNewSkillTier(e.target.value)}
            className="px-2.5 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-300 focus:outline-none focus:border-[#2FB6D9]"
          >
            <option value="Proven">Proven</option>
            <option value="Practiced">Practiced</option>
            <option value="Foundational">Foundational</option>
          </select>
          <button
            onClick={addSkill}
            disabled={!newSkillName.trim()}
            className="flex items-center space-x-1 px-3 py-1.5 rounded-xl bg-[#2FB6D9] hover:bg-[#2FB6D9]/80 text-[#04232E] text-xs font-bold disabled:opacity-50 transition-all"
          >
            <Plus className="h-3 w-3" />
            <span>Add Skill</span>
          </button>
        </div>
      </div>

      {/* Work Experience Timeline */}
      {profile.experiences?.length > 0 && (
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl shadow-black/40">
          <h3 className="text-sm font-semibold text-slate-200 flex items-center space-x-2 mb-4">
            <Clock className="h-4 w-4 text-brand-400" />
            <span>Work Experience</span>
          </h3>

          <div className="space-y-3">
            {profile.experiences.map((exp: any, idx: number) => (
              <div key={idx} className="px-4 py-3 rounded-xl bg-slate-950 border border-slate-800">
                <div className="flex items-center justify-between mb-1">
                  <h4 className="text-sm font-semibold text-white">{exp.title}</h4>
                  <span className="text-[11px] text-slate-500 font-mono">
                    {exp.start_date || '?'} – {exp.is_current ? 'Present' : exp.end_date || '?'}
                  </span>
                </div>
                <p className="text-xs text-brand-400 mb-1">{exp.company}</p>
                {exp.description && (
                  <p className="text-xs text-slate-400 leading-relaxed">{exp.description}</p>
                )}
                {exp.skills_used?.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-2">
                    {exp.skills_used.map((sk: string, si: number) => (
                      <span key={si} className="px-2 py-0.5 rounded-md bg-slate-800 text-[10px] text-slate-300 border border-slate-700">
                        {sk}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Saved Jobs Section (Fix 5) */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl shadow-black/40 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-200 flex items-center space-x-2">
            <Heart className="h-4 w-4 text-rose-400 fill-rose-400/30" />
            <span>Saved Jobs</span>
          </h3>
          <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-300 font-mono">
            {profile.saved_jobs?.length || 0} Saved
          </span>
        </div>

        {profile.saved_jobs && profile.saved_jobs.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {profile.saved_jobs.map((job: any, idx: number) => {
              const isReady = job.readiness === 'Ready'
              const isDev = job.readiness === 'Developing'
              return (
                <div
                  key={idx}
                  className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 flex flex-col justify-between"
                >
                  <div className="space-y-1">
                    <div className="flex items-start justify-between gap-2">
                      <h4 className="text-sm font-bold text-white tracking-tight">{job.title}</h4>
                      <span className={`px-2 py-0.5 rounded-md text-[10px] font-bold shrink-0 ${
                        isReady
                          ? 'bg-ready/20 text-emerald-300 border border-ready/40'
                          : isDev
                          ? 'bg-developing/20 text-amber-300 border border-developing/40'
                          : 'bg-gap/20 text-rose-300 border border-gap/40'
                      }`}>
                        {job.readiness || 'Saved'}
                      </span>
                    </div>
                    <p className="text-xs text-brand-400 font-medium">{job.company}</p>
                    <p className="text-[11px] text-slate-500">{job.location || 'Remote'} • {job.salary_range || 'Competitive'}</p>
                  </div>

                  <div className="flex items-center justify-between pt-2 border-t border-slate-800/80 text-[11px] text-slate-500">
                    <span>Saved: {new Date(job.action_date).toLocaleDateString()}</span>
                    {job.url && (
                      <a
                        href={job.url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-brand-400 hover:text-brand-300 flex items-center space-x-1 font-medium"
                      >
                        <span>View Posting</span>
                        <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        ) : (
          <div className="p-6 rounded-xl bg-slate-950/60 border border-dashed border-slate-800 text-center space-y-1">
            <Heart className="h-5 w-5 text-slate-600 mx-auto" />
            <p className="text-xs text-slate-400">No saved jobs yet.</p>
            <p className="text-[11px] text-slate-500">Click the "Save" button on any job match card to bookmark it here.</p>
          </div>
        )}
      </div>

      {/* Applied Jobs Section (Fix 5) */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl shadow-black/40 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-200 flex items-center space-x-2">
            <Send className="h-4 w-4 text-emerald-400" />
            <span>Applied Jobs</span>
          </h3>
          <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-300 font-mono">
            {profile.applied_jobs?.length || 0} Applied
          </span>
        </div>

        {profile.applied_jobs && profile.applied_jobs.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {profile.applied_jobs.map((job: any, idx: number) => {
              const isReady = job.readiness === 'Ready'
              const isDev = job.readiness === 'Developing'
              return (
                <div
                  key={idx}
                  className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 flex flex-col justify-between"
                >
                  <div className="space-y-1">
                    <div className="flex items-start justify-between gap-2">
                      <h4 className="text-sm font-bold text-white tracking-tight">{job.title}</h4>
                      <span className={`px-2 py-0.5 rounded-md text-[10px] font-bold shrink-0 ${
                        isReady
                          ? 'bg-ready/20 text-emerald-300 border border-ready/40'
                          : isDev
                          ? 'bg-developing/20 text-amber-300 border border-developing/40'
                          : 'bg-gap/20 text-rose-300 border border-gap/40'
                      }`}>
                        {job.readiness || 'Applied'}
                      </span>
                    </div>
                    <p className="text-xs text-brand-400 font-medium">{job.company}</p>
                    <p className="text-[11px] text-slate-500">{job.location || 'Remote'} • {job.salary_range || 'Competitive'}</p>
                  </div>

                  <div className="flex items-center justify-between pt-2 border-t border-slate-800/80 text-[11px] text-slate-500">
                    <span className="flex items-center space-x-1 text-emerald-400 font-medium">
                      <CheckCircle2 className="h-3 w-3" />
                      <span>Applied: {new Date(job.action_date).toLocaleDateString()}</span>
                    </span>
                    <div className="flex items-center space-x-3">
                      {onToggleJobAction && (
                        <button
                          onClick={() => onToggleJobAction(job, job.readiness, 'apply')}
                          className="text-slate-500 hover:text-red-400 transition-colors"
                          title="Remove from applied"
                        >
                          Remove
                        </button>
                      )}
                      {job.url && (
                        <a
                          href={job.url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-brand-400 hover:text-brand-300 flex items-center space-x-1 font-medium"
                        >
                          <span>View</span>
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        ) : (
          <div className="p-6 rounded-xl bg-slate-950/60 border border-dashed border-slate-800 text-center space-y-1">
            <Send className="h-5 w-5 text-slate-600 mx-auto" />
            <p className="text-xs text-slate-400">No applied jobs tracked yet.</p>
            <p className="text-[11px] text-slate-500">Click "Mark Applied" on any opportunity to track applications on your profile.</p>
          </div>
        )}
      </div>

      {/* Danger Zone: Delete Profile */}
      <div className="bg-red-950/20 border border-red-900/40 rounded-2xl p-6 shadow-xl space-y-3">
        <div className="flex items-center justify-between">
          <div className="space-y-1">
            <h3 className="text-sm font-semibold text-red-300 flex items-center space-x-2">
              <AlertTriangle className="h-4 w-4 text-red-400" />
              <span>Danger Zone</span>
            </h3>
            <p className="text-xs text-slate-400">
              Permanently delete this candidate profile ({profile.profile_id}) and all its associated match history and roadmaps.
            </p>
          </div>
          <button
            onClick={handleDeleteProfile}
            disabled={isDeletingProfile}
            className="px-4 py-2 rounded-xl bg-red-900/60 hover:bg-red-800 border border-red-700 text-red-200 text-xs font-semibold flex items-center space-x-1.5 transition-all disabled:opacity-50"
          >
            <Trash2 className="h-3.5 w-3.5" />
            <span>{isDeletingProfile ? 'Deleting...' : 'Delete Profile'}</span>
          </button>
        </div>
      </div>
    </div>
  )
}
