'use client'

import { useAuth } from '../../src/contexts/AuthContext'
import { useCredits } from '../../src/contexts/CreditsContext'
import { useRouter } from 'next/navigation'
import { useEffect, useState } from 'react'
import dynamicImport from 'next/dynamic'
import UltraPreviewHeader from '../../src/components/UltraPreviewHeader'
import { submitSomeActionJob } from '../../src/utils/api'

export const dynamic = 'force-dynamic'

const AuthButton = dynamicImport(() => import('../../src/components/AuthButton'), { ssr: false })
const CreditsIndicator = dynamicImport(() => import('../../src/components/CreditsIndicator').then(mod => ({ default: mod.CreditsIndicator })), { ssr: false })

// PosterLab design tokens
const TOKENS = {
  paper: "#F6F3EE",
  ink: "#0D0D0D",
  grid: "#D9D6CF",
  blue: "#1F6FFF",
  violet: "#6D3CF0",
  yellow: "#FFD400",
  mint: "#00D38D",
}

export default function ProjectsPage() {
  const { user } = useAuth()
  const { refreshCredits } = useCredits()
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<string | null>(null)

  useEffect(() => {
    if (!user) {
      router.push('/login')
    }
  }, [user, router])

  const handleSomeAction = async () => {
    setLoading(true)
    setResult(null)

    try {
      const response = await submitSomeActionJob({
        param1: "test input"
      })

      setResult(`Job created: ${response.id}`)

      // Refresh credits after action
      await refreshCredits()
    } catch (error) {
      console.error('Failed to submit action:', error)
      setResult(`Error: ${error instanceof Error ? error.message : 'Unknown error'}`)
    } finally {
      setLoading(false)
    }
  }

  if (!user) {
    return <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">Loading...</div>
    </div>
  }

  return (
    <div className="min-h-screen" style={{ background: TOKENS.paper, color: TOKENS.ink }}>
      {/* Top Navigation */}
      <UltraPreviewHeader
        rightContent={
          <>
            <CreditsIndicator />
            <AuthButton />
          </>
        }
      />

      <main className="max-w-7xl mx-auto px-6 py-12">
        <div className="text-center space-y-8">
          <h1
            className="text-5xl font-extrabold tracking-tight leading-[0.9]"
            style={{
              fontFamily: '"Bebas Neue", "Arial Black", sans-serif',
              color: TOKENS.ink
            }}
          >
            TEST PAGE
          </h1>

          <button
            onClick={handleSomeAction}
            disabled={loading}
            className="px-10 py-5 rounded-xl font-bold text-white transition-all hover:scale-105 hover:shadow-xl uppercase tracking-wide disabled:opacity-50 disabled:cursor-not-allowed"
            style={{
              background: TOKENS.blue,
              fontSize: '16px',
              height: '64px',
              minWidth: '240px'
            }}
          >
            {loading ? 'PROCESSING...' : 'SOME ACTION'}
          </button>

          {result && (
            <div
              className="max-w-2xl mx-auto p-6 rounded-xl border-2"
              style={{
                background: 'white',
                border: `2px solid ${TOKENS.grid}`,
                color: TOKENS.ink
              }}
            >
              <p className="font-mono text-sm break-all">{result}</p>
            </div>
          )}
        </div>
      </main>
    </div>
  )
}
