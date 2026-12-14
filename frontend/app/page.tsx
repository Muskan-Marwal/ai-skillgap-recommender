'use client'

import React, { useState, useEffect } from 'react'
import { Navbar } from '@/components/Navbar'
import { ResumeUploader } from '@/components/ResumeUploader'
import { MatchList } from '@/components/MatchList'
import { ExplainModal } from '@/components/ExplainModal'
import { RoadmapView } from '@/components/RoadmapView'
import { InterviewPrepView } from '@/components/InterviewPrepView'
import { FairnessAuditView } from '@/components/FairnessAuditView'
import { ResumeEnhanceView } from '@/components/ResumeEnhanceView'
import { HistoryView } from '@/components/HistoryView'
import { ManualJDView } from '@/components/ManualJDView'
import { ProfileView } from '@/components/ProfileView'
import { WeightSlidersDrawer } from '@/components/WeightSlidersDrawer'
import { ScreeningTestView } from '@/components/ScreeningTestView'

export default function Home() {
  const [activeTab, setActiveTab] = useState<string>('matches')
  const [profile, setProfile] = useState<any>(null)
  const [matches, setMatches] = useState<any[]>([])
  const [targetRole, setTargetRole] = useState<string>('Software Engineer')
  const [locationFilter, setLocationFilter] = useState<string>('Remote')
  const [isLoadingJobs, setIsLoadingJobs] = useState<boolean>(false)
  const [selectedExplainMatch, setSelectedExplainMatch] = useState<any>(null)
  const [selectedPrepJob, setSelectedPrepJob] = useState<any>(null)
  const [isSlidersOpen, setIsSlidersOpen] = useState<boolean>(false)
  const [darkMode, setDarkMode] = useState<boolean>(true)

  const [rankingWeights, setRankingWeights] = useState({
    skill_fit: 0.50,
    location_fit: 0.20,
    market_trend: 0.15,
    growth_potential: 0.15
  })

  // Load candidate profile from localStorage on mount for returning visits (T2)
  useEffect(() => {
    const savedPid = localStorage.getItem('ai_skillgap_profile_id')
    if (savedPid) {
      fetchProfile(savedPid)
    }
  }, [])

  const fetchProfile = async (pid: string) => {
    try {
      const res = await fetch(`/api/profile/${pid}`)
      if (res.ok) {
        const data = await res.json()
        setProfile(data)
        const role = data.target_role || data.target_role_suggested || 'Software Engineer'
        const loc = data.location_preference || 'Remote'
        setTargetRole(role)
        setLocationFilter(loc)
        if (data.screening?.status === 'completed') {
          setActiveTab('matches')
          fetchScopedMatches(data.profile_id, role, rankingWeights, loc)
        } else {
          setActiveTab('screening')
          setMatches([])
        }
      }
    } catch (e) {
      console.error(e)
    }
  }

  const handleProfileCreated = (newProfile: any) => {
    setProfile(newProfile)
    localStorage.setItem('ai_skillgap_profile_id', newProfile.profile_id)
    const role = newProfile.target_role || newProfile.target_role_suggested || 'Software Engineer'
    const loc = newProfile.location_preference || 'Remote'
    setTargetRole(role)
    setLocationFilter(loc)
    if (newProfile.screening?.status === 'completed') {
      setActiveTab('matches')
      fetchScopedMatches(newProfile.profile_id, role, rankingWeights, loc)
    } else {
      setActiveTab('screening')
      setMatches([])
    }
  }

  const fetchScopedMatches = async (pid: string, role: string, weights: any, location?: string) => {
    setIsLoadingJobs(true)
    const activeLoc = location || locationFilter || 'Remote'
    try {
      const res = await fetch('/api/jobs/scoped', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: pid,
          target_role: role,
          location: activeLoc,
          weights: weights
        })
      })
      if (res.ok) {
        const data = await res.json()
        setMatches(data)
      }
    } catch (e) {
      console.error(e)
    } finally {
      setIsLoadingJobs(false)
    }
  }

  const handleFindMatches = (roleToSearch: string, locToSearch?: string) => {
    setTargetRole(roleToSearch)
    const loc = locToSearch || locationFilter || 'Remote'
    if (locToSearch) setLocationFilter(locToSearch)
    if (profile?.profile_id) {
      fetchScopedMatches(profile.profile_id, roleToSearch, rankingWeights, loc)
    }
    setActiveTab('matches')
  }

  const handleLocationChange = (newLoc: string) => {
    setLocationFilter(newLoc)
    if (profile?.profile_id) {
      fetchScopedMatches(profile.profile_id, targetRole, rankingWeights, newLoc)
    }
  }

  const handleUpdateWeights = async (newWeights: any) => {
    setRankingWeights(newWeights)
    if (profile?.profile_id && matches.length > 0) {
      setIsLoadingJobs(true)
      try {
        const res = await fetch('/api/match/rerank', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            profile_id: profile.profile_id,
            target_role: targetRole,
            location: locationFilter,
            weights: newWeights
          })
        })
        if (res.ok) {
          const data = await res.json()
          setMatches(data)
        }
      } catch (e) {
        console.error(e)
      } finally {
        setIsLoadingJobs(false)
      }
    }
  }

  const handleLogFeedback = async (jobId: string, thumbsUp: boolean | null, applied: boolean) => {
    if (!profile?.profile_id) return
    try {
      await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: profile.profile_id,
          job_id: jobId,
          thumbs_up: thumbsUp,
          applied: applied
        })
      })
    } catch (e) {
      console.error(e)
    }
  }

  const handleSelectJobForPrep = (match: any) => {
    setSelectedPrepJob(match.job)
    setActiveTab('interview')
  }

  const handleSwitchProfile = (pid: string) => {
    localStorage.setItem('ai_skillgap_profile_id', pid)
    fetchProfile(pid)
  }

  const handleCreateNewProfile = async (name: string, role?: string) => {
    try {
      const res = await fetch('/api/profile/create-empty', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: name,
          target_role: role || 'Software Engineer',
          location_preference: 'Remote'
        })
      })
      if (res.ok) {
        const created = await res.json()
        setProfile(created)
        localStorage.setItem('ai_skillgap_profile_id', created.profile_id)
        setTargetRole(created.target_role || 'Software Engineer')
        setMatches([])
        setActiveTab('screening')
      }
    } catch (e) {
      console.error(e)
    }
  }

  const handleDeleteProfile = async (deletedPid: string) => {
    try {
      localStorage.removeItem('ai_skillgap_profile_id')
      const res = await fetch('/api/profiles/recent')
      if (res.ok) {
        const recents = await res.json()
        const nextProfile = recents.find((p: any) => p.profile_id !== deletedPid)
        if (nextProfile) {
          handleSwitchProfile(nextProfile.profile_id)
        } else {
          setProfile(null)
          setMatches([])
          setActiveTab('matches')
        }
      }
    } catch (e) {
      console.error(e)
      setProfile(null)
      setMatches([])
    }
  }

  const handleToggleJobAction = async (job: any, readiness: string, actionType: 'save' | 'apply') => {
    if (!profile?.profile_id) return
    try {
      const res = await fetch('/api/profile/toggle-job-action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profile_id: profile.profile_id,
          job_id: job.id || job.job_id,
          title: job.title,
          company: job.company,
          location: job.location || 'Remote',
          salary_range: job.salary_range || 'Competitive',
          readiness: readiness || job.readiness || 'Ready',
          url: job.url || null,
          action_type: actionType
        })
      })
      if (res.ok) {
        const updated = await res.json()
        setProfile(updated)
      }
    } catch (e) {
      console.error(e)
    }
  }

  const handleLoadHistoricalRun = (historicalResults: any[], histRole: string) => {
    setMatches(historicalResults)
    setTargetRole(histRole)
    setActiveTab('matches')
  }

  return (
    <div className="min-h-screen flex flex-col bg-[#0A1D2B] text-[#EAF7FB] selection:bg-[#2FB6D9] selection:text-[#04232E]">
      {/* Navigation Header */}
      {(!profile || profile.screening?.status === 'completed') && <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        profile={profile}
        onOpenSliders={() => setIsSlidersOpen(true)}
        onSwitchProfile={handleSwitchProfile}
        onCreateNewProfile={handleCreateNewProfile}
        darkMode={darkMode}
        setDarkMode={setDarkMode}
      />}

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {/* Candidate Resume & Profile Card */}
        <ResumeUploader
          onProfileCreated={handleProfileCreated}
          onFindMatches={handleFindMatches}
          currentProfile={profile}
          isLoading={isLoadingJobs}
          activeLocation={locationFilter}
          onLocationChange={handleLocationChange}
        />

        {profile && profile.screening?.status !== 'completed' && (
          <ScreeningTestView profile={profile} onComplete={(updated) => {
            setProfile(updated)
            setActiveTab('matches')
            fetchScopedMatches(updated.profile_id, updated.target_role || 'Software Engineer', rankingWeights, updated.location_preference || 'Remote')
          }} />
        )}

        {/* Tab-driven View Switching */}
        {(!profile || profile.screening?.status === 'completed') && <>
        {activeTab === 'matches' && (
          <MatchList
            matches={matches}
            profile={profile}
            onToggleJobAction={handleToggleJobAction}
            onSelectJobForExplain={(m) => setSelectedExplainMatch(m)}
            onSelectJobForPrep={handleSelectJobForPrep}
            onLogFeedback={handleLogFeedback}
            isLoading={isLoadingJobs}
            targetRole={targetRole}
            activeLocation={locationFilter}
            onLocationChange={handleLocationChange}
          />
        )}

        {activeTab === 'roadmap' && (
          <RoadmapView profile={profile} />
        )}

        {activeTab === 'interview' && (
          <InterviewPrepView
            profile={profile}
            selectedJob={selectedPrepJob}
            matches={matches}
          />
        )}

        {activeTab === 'fairness' && (
          <FairnessAuditView profile={profile} />
        )}

        {activeTab === 'enhance' && (
          <ResumeEnhanceView
            profile={profile}
            matches={matches}
          />
        )}

        {activeTab === 'history' && (
          <HistoryView
            profile={profile}
            onLoadHistoricalRun={handleLoadHistoricalRun}
          />
        )}

        {activeTab === 'profile' && (
          <ProfileView
            profile={profile}
            onProfileUpdated={handleProfileCreated}
            onDeleteProfile={handleDeleteProfile}
            onToggleJobAction={handleToggleJobAction}
          />
        )}

        {activeTab === 'manual' && (
          <ManualJDView
            profile={profile}
            onOpenExplain={(m) => setSelectedExplainMatch(m)}
            onOpenPrep={handleSelectJobForPrep}
          />
        )}
        </>}
      </main>

      {/* Deep-Dive Explainability Modal (T6) */}
      {(!profile || profile.screening?.status === 'completed') && <ExplainModal
        match={selectedExplainMatch}
        profile={profile}
        isOpen={!!selectedExplainMatch}
        onClose={() => setSelectedExplainMatch(null)}
      />}

      {/* Weight Customization Sliders Drawer (T12) */}
      {(!profile || profile.screening?.status === 'completed') && <WeightSlidersDrawer
        isOpen={isSlidersOpen}
        onClose={() => setIsSlidersOpen(false)}
        weights={rankingWeights}
        onUpdateWeights={handleUpdateWeights}
      />}

      {/* Footer */}
      <footer className="border-t border-slate-800/80 py-6 bg-slate-950 text-center text-xs text-slate-500">
        <p>AI Skill-Gap Analyzer & Job Recommender • Evidence-Weighted Profiling • Free Open Source Architecture</p>
      </footer>
    </div>
  )
}
