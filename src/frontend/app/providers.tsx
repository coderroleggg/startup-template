'use client'

import { AuthProvider } from '../src/contexts/AuthContext'
import { CreditsProvider } from '../src/contexts/CreditsContext'
import ToastContainer from '../src/components/ToastContainer'

export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <AuthProvider>
      <CreditsProvider>
        {children}
        <ToastContainer />
      </CreditsProvider>
    </AuthProvider>
  )
}