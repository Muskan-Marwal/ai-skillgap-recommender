import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'AI Skill-Gap Analyzer & Job Recommender',
  description: 'Evidence-based candidate profiling, scoped live matches, adaptive roadmaps & interview prep.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen antialiased bg-slate-950 text-slate-100">
        {children}
      </body>
    </html>
  )
}
