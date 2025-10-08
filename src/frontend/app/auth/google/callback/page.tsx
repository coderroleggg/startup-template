'use client'

import { useEffect, useState, Suspense } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { useAuth } from '../../../../src/contexts/AuthContext'

function GoogleCallbackContent() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { handleGoogleCallback } = useAuth()
  const [error, setError] = useState<string | null>(null)
  const [status, setStatus] = useState<string>('Processing authentication...')

  useEffect(() => {
    const processCallback = async () => {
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

        setStatus('Exchanging code for token...')
        
        // Call the backend to exchange the code for tokens
        const response = await fetch(`${process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}/api/auth/google/callback`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ code, state }),
        })

        if (!response.ok) {
          let errorMessage = 'Authentication failed'
          try {
            const errorData = await response.json()
            errorMessage = errorData.detail || errorMessage
          } catch {
            errorMessage = `HTTP ${response.status}: ${response.statusText}`
          }
          throw new Error(errorMessage)
        }

        const tokenData = await response.json()
        
        setStatus('Saving authentication...')
        
        // Store tokens
        if (tokenData.access_token) {
          localStorage.setItem('authToken', tokenData.access_token)
        }
        if (tokenData.refresh_token) {
          localStorage.setItem('refreshToken', tokenData.refresh_token)
        }
        
        // Update auth context
        if (handleGoogleCallback) {
          await handleGoogleCallback(tokenData)
        }
        
        setStatus('Success! Redirecting...')
        
        // Check for saved redirect path
        const redirectPath = localStorage.getItem('redirect_after_login')
        if (redirectPath) {
          localStorage.removeItem('redirect_after_login')
          router.push(redirectPath)
        } else {
          router.push('/projects')
        }
        
      } catch (error) {
        console.error('Auth callback error:', error)
        setError(error instanceof Error ? error.message : 'Authentication failed')
      }
    }

    processCallback()
  }, [searchParams, router, handleGoogleCallback])

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50 p-4">
        <div className="bg-white p-8 rounded-lg shadow-lg max-w-md w-full text-center">
          <h1 className="text-2xl font-bold text-red-600 mb-4">Authentication Error</h1>
          <p className="text-gray-700 mb-6">{error}</p>
          <button
            onClick={() => router.push('/login')}
            className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-6 rounded-md transition-colors"
          >
            Back to Login
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50">
      <div className="bg-white p-8 rounded-lg shadow-lg max-w-md w-full text-center">
        <div className="mb-4">
          <div className="inline-block h-10 w-10 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
        </div>
        <h1 className="text-xl font-semibold text-gray-800 mb-2">Signing you in</h1>
        <p className="text-gray-600">{status}</p>
      </div>
    </div>
  )
}

function LoadingState() {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50">
      <div className="bg-white p-8 rounded-lg shadow-lg max-w-md w-full text-center">
        <div className="mb-4">
          <div className="inline-block h-10 w-10 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
        </div>
        <h1 className="text-xl font-semibold text-gray-800 mb-2">Loading...</h1>
        <p className="text-gray-600">Please wait</p>
      </div>
    </div>
  )
}

export default function GoogleCallback() {
  return (
    <Suspense fallback={<LoadingState />}>
      <GoogleCallbackContent />
    </Suspense>
  )
}