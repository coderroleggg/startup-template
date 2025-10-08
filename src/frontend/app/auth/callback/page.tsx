'use client'

import { useEffect, useState, Suspense } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { authApi } from '../../../src/utils/api'
import { useAuth } from '../../../src/contexts/AuthContext'

export const dynamic = 'force-dynamic'

function CallbackContent() {
  const [error, setError] = useState<string | null>(null)
  const searchParams = useSearchParams()
  const router = useRouter()
  const { refreshUser } = useAuth()

  useEffect(() => {
    const handleCallback = async () => {
      try {
        if (!searchParams) {
          setError('Missing search parameters')
          return
        }
        
        const code = searchParams.get('code')
        const state = searchParams.get('state')

        if (!code || !state) {
          setError('Missing authentication parameters')
          return
        }

        await authApi.handleGoogleCallback(code, state)
        await refreshUser()
        router.push('/projects')
      } catch (error) {
        setError('Authentication failed')
      }
    }

    handleCallback()
  }, [searchParams, router, refreshUser])

  if (error) {
    return (
      <div className="h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="text-red-600 text-lg font-medium">{error}</div>
          <button
            onClick={() => router.push('/login')}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            Try Again
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="h-screen flex items-center justify-center bg-gray-50">
      <div className="text-gray-600 text-lg">Signing you in...</div>
    </div>
  )
}

export default function AuthCallbackPage() {
  return (
    <Suspense fallback={<div className="h-screen flex items-center justify-center">Loading...</div>}>
      <CallbackContent />
    </Suspense>
  )
}