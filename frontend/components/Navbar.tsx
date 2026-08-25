'use client'

import React, { useState, useRef, useEffect } from 'react'
import { 
  Compass, 
  Map, 
  Mic, 
  Scale, 
  Sparkles, 
  History, 
  FileText, 
  User, 
  SlidersHorizontal,
  ChevronDown,
  MoreHorizontal
} from 'lucide-react'

interface NavbarProps {
  activeTab: string
  setActiveTab: (tab: string) => void
  profile: any
  onOpenSliders: () => void
  onSwitchProfile?: (pid: string) => void
  onCreateNewProfile?: (name: string, role?: string) => void
  darkMode: boolean
  setDarkMode: (val: boolean) => void
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  profile,
  onOpenSliders,
  onSwitchProfile,
  onCreateNewProfile,
  darkMode,
  setDarkMode
}) => {
  const [isMoreOpen, setIsMoreOpen] = useState(false)
  const [isProfileMenuOpen, setIsProfileMenuOpen] = useState(false)
  const [recentProfiles, setRecentProfiles] = useState<any[]>([])
  const [newProfileName, setNewProfileName] = useState('')
  const [isCreatingNew, setIsCreatingNew] = useState(false)
  const moreRef = useRef<HTMLDivElement>(null)
  const profileRef = useRef<HTMLDivElement>(null)

  // Primary 3 visible navigation pills
  const mainTabs = [
    { id: 'matches', label: 'Matches', icon: Compass },
    { id: 'roadmap', label: 'Career Roadmap', icon: Map },
    { id: 'interview', label: 'Interview Prep', icon: Mic },
  ]

  // Collapsed secondary items
  const overflowTabs = [
    { id: 'profile', label: 'My Profile', icon: User },
    { id: 'fairness', label: 'Fairness Audit', icon: Scale },
    { id: 'enhance', label: 'ATS & Skills', icon: Sparkles },
    { id: 'history', label: 'Match History', icon: History },
    { id: 'manual', label: 'Custom JD', icon: FileText },
  ]

  const isOverflowActive = overflowTabs.some((t) => t.id === activeTab)

  // Fetch recent profiles when opening profile menu
  useEffect(() => {
    if (isProfileMenuOpen) {
      fetch('/api/profiles/recent')
        .then((res) => res.json())
        .then((data) => {
          if (Array.isArray(data)) {
            setRecentProfiles(data)
          }
        })
        .catch((err) => console.error(err))
    }
  }, [isProfileMenuOpen])

  // Close dropdown on outside click
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (moreRef.current && !moreRef.current.contains(e.target as Node)) {
        setIsMoreOpen(false)
      }
      if (profileRef.current && !profileRef.current.contains(e.target as Node)) {
        setIsProfileMenuOpen(false)
        setIsCreatingNew(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  const handleCreateSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (newProfileName.trim() && onCreateNewProfile) {
      onCreateNewProfile(newProfileName.trim())
      setNewProfileName('')
      setIsCreatingNew(false)
      setIsProfileMenuOpen(false)
    }
  }

  return (
    <header className="sticky top-0 z-30 w-full border-b border-[#1a3a52] bg-[#0E2A3D]/95 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Fix 7: Icon-Only Logo — true aspect ratio, no square crop */}
          <div
            className="flex items-center px-2 cursor-pointer select-none"
            onClick={() => setActiveTab('matches')}
            title="SkillGap"
          >
            <img
              src="/assets/skillgap-icon-only.png"
              alt="SkillGap"
              className="h-10 w-auto object-contain"
            />
          </div>

          {/* Fix 2: Decluttered Visible Nav Pills + 'More' Overflow Dropdown */}
          <nav className="hidden md:flex items-center space-x-1.5">
            {mainTabs.map((tab) => {
              const Icon = tab.icon
              const isActive = activeTab === tab.id
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 px-3.5 py-2 rounded-xl text-sm font-medium transition-all ${
                    isActive
                      ? 'bg-[#2FB6D9]/20 text-[#2FB6D9] border border-[#2FB6D9]/40 shadow-sm'
                      : 'text-[#EAF7FB]/70 hover:text-[#EAF7FB] hover:bg-white/5'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{tab.label}</span>
                </button>
              )
            })}

            {/* 'More' Overflow Menu */}
            <div className="relative" ref={moreRef}>
              <button
                onClick={() => setIsMoreOpen(!isMoreOpen)}
                className={`flex items-center space-x-1.5 px-3 py-2 rounded-xl text-sm font-medium transition-all ${
                  isOverflowActive
                    ? 'bg-[#2FB6D9]/20 text-[#2FB6D9] border border-[#2FB6D9]/40'
                    : 'text-[#EAF7FB]/70 hover:text-[#EAF7FB] hover:bg-white/5'
                }`}
              >
                <MoreHorizontal className="h-4 w-4" />
                <span>More</span>
                <ChevronDown className={`h-3.5 w-3.5 transition-transform duration-200 ${isMoreOpen ? 'rotate-180' : ''}`} />
              </button>

              {isMoreOpen && (
                <div className="absolute left-0 mt-2 w-56 rounded-2xl bg-[#0E2A3D] border border-[#1a3a52] shadow-2xl p-1.5 z-50 space-y-0.5 animate-fadeIn">
                  {overflowTabs.map((tab) => {
                    const Icon = tab.icon
                    const isActive = activeTab === tab.id
                    return (
                      <button
                        key={tab.id}
                        onClick={() => {
                          setActiveTab(tab.id)
                          setIsMoreOpen(false)
                        }}
                        className={`w-full flex items-center space-x-2.5 px-3 py-2 rounded-xl text-xs font-medium transition-colors ${
                          isActive
                            ? 'bg-[#2FB6D9]/20 text-[#2FB6D9]'
                            : 'text-[#EAF7FB]/80 hover:bg-white/5 hover:text-[#EAF7FB]'
                        }`}
                      >
                        <Icon className="h-4 w-4 text-[#2FB6D9]" />
                        <span>{tab.label}</span>
                      </button>
                    )
                  })}

                  <div className="pt-1.5 mt-1.5 border-t border-[#1a3a52]">
                    <button
                      onClick={() => {
                        onOpenSliders()
                        setIsMoreOpen(false)
                      }}
                      className="w-full flex items-center space-x-2.5 px-3 py-2 rounded-xl text-xs font-medium text-[#EAF7FB]/80 hover:bg-white/5 hover:text-[#EAF7FB] transition-colors"
                    >
                      <SlidersHorizontal className="h-4 w-4 text-[#2FB6D9]" />
                      <span>Ranking Weights</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
          </nav>

          {/* Right Side: Local Multi-Profile Switcher (Module C) */}
          <div className="relative" ref={profileRef}>
            <button
              onClick={() => setIsProfileMenuOpen(!isProfileMenuOpen)}
              className="flex items-center space-x-2 px-3 py-1.5 rounded-xl bg-[#132D3F] border border-[#1a3a52] hover:border-[#2FB6D9]/50 text-xs transition-all cursor-pointer group"
              title="Switch Profile or View Profile"
            >
              <div className={`h-2 w-2 rounded-full ${profile ? 'bg-ready animate-pulse' : 'bg-slate-500'}`} />
              <span className="text-[#EAF7FB] font-medium max-w-[130px] truncate group-hover:text-white">
                {profile ? (profile.name || 'Candidate') : 'Select Profile'}
              </span>
              <ChevronDown className={`h-3 w-3 text-[#2FB6D9] transition-transform duration-200 ${isProfileMenuOpen ? 'rotate-180' : ''}`} />
            </button>

            {isProfileMenuOpen && (
              <div className="absolute right-0 mt-2 w-64 rounded-2xl bg-[#0E2A3D] border border-[#1a3a52] shadow-2xl p-2.5 z-50 space-y-2 animate-fadeIn text-xs">
                <div className="flex items-center justify-between px-2 py-1 text-slate-400 font-semibold uppercase tracking-wider text-[10px]">
                  <span>Profiles</span>
                  <button
                    onClick={() => setIsCreatingNew(!isCreatingNew)}
                    className="text-[#2FB6D9] hover:underline flex items-center space-x-0.5 normal-case font-medium"
                  >
                    <span>+ New Profile</span>
                  </button>
                </div>

                {/* New Profile Inline Input */}
                {isCreatingNew && (
                  <form onSubmit={handleCreateSubmit} className="p-2 rounded-xl bg-[#132D3F] border border-[#1a3a52] space-y-1.5">
                    <input
                      type="text"
                      placeholder="Candidate Name"
                      value={newProfileName}
                      onChange={(e) => setNewProfileName(e.target.value)}
                      className="w-full px-2.5 py-1.5 rounded-lg bg-[#0A1D2B] border border-[#1a3a52] text-white text-xs placeholder-slate-500 focus:outline-none focus:border-[#2FB6D9]"
                      autoFocus
                    />
                    <div className="flex justify-end space-x-1.5">
                      <button
                        type="button"
                        onClick={() => setIsCreatingNew(false)}
                        className="px-2 py-1 rounded text-[11px] text-slate-400 hover:text-white"
                      >
                        Cancel
                      </button>
                      <button
                        type="submit"
                        disabled={!newProfileName.trim()}
                        className="px-2.5 py-1 rounded bg-[#2FB6D9] hover:bg-[#2FB6D9]/80 text-[#04232E] font-bold text-[11px] disabled:opacity-50"
                      >
                        Create
                      </button>
                    </div>
                  </form>
                )}

                {/* Profiles List */}
                <div className="max-h-48 overflow-y-auto space-y-1 pr-1 scrollbar-thin">
                  {recentProfiles.length > 0 ? (
                    recentProfiles.map((p) => {
                      const isActive = profile?.profile_id === p.profile_id
                      return (
                        <button
                          key={p.profile_id}
                          onClick={() => {
                            if (onSwitchProfile) onSwitchProfile(p.profile_id)
                            setIsProfileMenuOpen(false)
                          }}
                          className={`w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-left transition-colors ${
                            isActive
                              ? 'bg-[#2FB6D9]/20 text-[#2FB6D9] font-semibold border border-[#2FB6D9]/30'
                              : 'text-[#EAF7FB]/80 hover:bg-white/5 hover:text-white'
                          }`}
                        >
                          <div className="truncate pr-2">
                            <p className="truncate text-xs">{p.name || 'Anonymous'}</p>
                            <p className="text-[10px] text-slate-400 truncate">{p.target_role || 'General'}</p>
                          </div>
                          {isActive && <div className="h-1.5 w-1.5 rounded-full bg-[#2FB6D9] shrink-0" />}
                        </button>
                      )
                    })
                  ) : (
                    <p className="text-[11px] text-slate-400 px-2 py-1">No profiles found.</p>
                  )}
                </div>

                {profile && (
                  <div className="pt-2 border-t border-[#1a3a52]">
                    <button
                      onClick={() => {
                        setActiveTab('profile')
                        setIsProfileMenuOpen(false)
                      }}
                      className="w-full flex items-center justify-center space-x-1.5 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-white text-xs font-medium transition-colors"
                    >
                      <User className="h-3.5 w-3.5 text-[#2FB6D9]" />
                      <span>View & Edit Active Profile</span>
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Mobile Navigation Row */}
        <div className="md:hidden flex items-center space-x-1.5 overflow-x-auto py-2.5 border-t border-[#1a3a52] scrollbar-none">
          {mainTabs.concat(overflowTabs).map((tab) => {
            const Icon = tab.icon
            const isActive = activeTab === tab.id
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-medium whitespace-nowrap transition-all ${
                  isActive
                    ? 'bg-[#2FB6D9]/20 text-[#2FB6D9] border border-[#2FB6D9]/40'
                    : 'text-[#EAF7FB]/70 hover:text-[#EAF7FB]'
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                <span>{tab.label}</span>
              </button>
            )
          })}
        </div>
      </div>
    </header>
  )
}



