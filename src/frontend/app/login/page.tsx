'use client'

import { useAuth } from '../../src/contexts/AuthContext'
import { useRouter } from 'next/navigation'
import { useEffect } from 'react'
import Link from 'next/link'
import UltraPreviewHeader from '../../src/components/UltraPreviewHeader'

export const dynamic = 'force-dynamic'

export default function LoginPage() {
  const { user, signIn } = useAuth()
  const router = useRouter()

  useEffect(() => {
    if (user) {
      router.push('/projects')
    }
  }, [user, router])

  if (user) {
    return (
      <div style={{ 
        minHeight: '100vh', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        backgroundColor: '#F6F3EE'
      }}>
        <div style={{ 
          fontFamily: 'Inter, system-ui, sans-serif',
          color: '#0D0D0D',
          fontSize: '16px',
          fontWeight: '500'
        }}>
          Redirecting...
        </div>
      </div>
    )
  }

  return (
    <div style={{ 
      minHeight: '100vh', 
      backgroundColor: '#F6F3EE',
      display: 'flex',
      flexDirection: 'column'
    }}>
      <UltraPreviewHeader />
      
      {/* Main Content */}
      <main style={{ 
        flex: 1,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '32px',
        position: 'relative'
      }}>
        {/* Geometric Background Elements */}
        <div style={{
          position: 'absolute',
          top: '15%',
          right: '10%',
          width: '120px',
          height: '120px',
          backgroundColor: '#FF4444',
          borderRadius: '12px',
          transform: 'rotate(15deg)',
          opacity: '0.1',
          zIndex: 1
        }} />
        <div style={{
          position: 'absolute',
          bottom: '20%',
          left: '8%',
          width: '80px',
          height: '80px',
          backgroundColor: '#1F6FFF',
          borderRadius: '50%',
          opacity: '0.08',
          zIndex: 1
        }} />
        <div style={{
          position: 'absolute',
          top: '25%',
          left: '15%',
          width: '2px',
          height: '200px',
          backgroundColor: '#0D0D0D',
          opacity: '0.05',
          zIndex: 1
        }} />

        {/* Login Card */}
        <div style={{ 
          backgroundColor: '#FFFFFF',
          borderRadius: '12px',
          padding: '48px',
          maxWidth: '480px',
          width: '100%',
          border: '1px solid #E5E2DA',
          position: 'relative',
          zIndex: 2
        }}>
          <div style={{ textAlign: 'center', marginBottom: '40px' }}>
            {/* Poster-style Title */}
            <h1 style={{ 
              fontSize: '64px',
              fontWeight: '900',
              color: '#0D0D0D',
              margin: '0 0 8px 0',
              lineHeight: '0.9',
              letterSpacing: '-0.02em',
              textTransform: 'uppercase',
              fontFamily: 'system-ui, -apple-system, sans-serif'
            }}>
              SIGN
              <br />
              IN
            </h1>
            <p style={{ 
              color: '#666359',
              fontSize: '16px',
              fontWeight: '500',
              margin: '0',
              fontFamily: 'Inter, system-ui, sans-serif',
              letterSpacing: '-0.01em'
            }}>
              Continue to your YouTube preview lab
            </p>
          </div>
          
          {/* Google Sign In Button */}
          <button
            onClick={signIn}
            style={{
              width: '100%',
              backgroundColor: '#1F6FFF',
              color: '#FFFFFF',
              height: '56px',
              borderRadius: '12px',
              border: 'none',
              fontFamily: 'Inter, system-ui, sans-serif',
              fontSize: '16px',
              fontWeight: '600',
              textTransform: 'uppercase',
              letterSpacing: '0.02em',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '12px',
              cursor: 'pointer',
              transition: 'all 150ms ease-out',
              position: 'relative',
              overflow: 'hidden'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.backgroundColor = '#0D5CE8'
              e.currentTarget.style.transform = 'translateY(-1px)'
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.backgroundColor = '#1F6FFF'
              e.currentTarget.style.transform = 'translateY(0px)'
            }}
            onMouseDown={(e) => {
              e.currentTarget.style.transform = 'translateY(0px)'
            }}
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
              <path fill="currentColor" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
              <path fill="currentColor" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
              <path fill="currentColor" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
            </svg>
            Continue with Google
          </button>
          
          {/* Back to Home Link */}
          <div style={{ marginTop: '32px', textAlign: 'center' }}>
            <Link 
              href="/" 
              style={{ 
                color: '#999080',
                fontSize: '14px',
                fontWeight: '500',
                textDecoration: 'none',
                fontFamily: 'Inter, system-ui, sans-serif',
                letterSpacing: '-0.01em',
                transition: 'color 150ms ease-out'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.color = '#666359'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.color = '#999080'
              }}
            >
              ← Back to home
            </Link>
          </div>
        </div>
      </main>
    </div>
  )
}