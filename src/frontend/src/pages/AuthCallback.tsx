import { useEffect, useState } from 'react'
import { authApi } from '../utils/api'

const AuthCallback = () => {
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const handleCallback = async () => {
      try {
        const params = new URLSearchParams(window.location.search)
        const code = params.get('code')
        const state = params.get('state')

        if (!code || !state) {
          setError('Missing authentication parameters')
          return
        }

        await authApi.handleGoogleCallback(code, state)
        window.close()
      } catch (error) {
        setError('Authentication failed')
      }
    }

    handleCallback()
  }, [])

  if (error) {
    return (
      <div className="h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="text-red-600 text-lg font-medium">{error}</div>
          <button
            onClick={() => window.close()}
            className="mt-4 px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
          >
            Close
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="h-screen flex items-center justify-center bg-gray-50">
      <div className="text-gray-600 text-lg">Signing in...</div>
    </div>
  )
}

export default AuthCallback