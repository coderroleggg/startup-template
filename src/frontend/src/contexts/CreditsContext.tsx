'use client'

import { createContext, useContext, useState, useEffect, useCallback } from 'react'
import type { ReactNode } from 'react'
import { api } from '../utils/api'
import { useAuth } from './AuthContext'

interface CreditsContextType {
  credits: number | null
  isLoading: boolean
  isError: boolean
  refreshCredits: () => Promise<void>
}

const CreditsContext = createContext<CreditsContextType>({
  credits: null,
  isLoading: true,
  isError: false,
  refreshCredits: async () => {},
})

export const useCredits = () => useContext(CreditsContext)

export const CreditsProvider = ({ children }: { children: ReactNode }) => {
  const { user, isAuthenticated, isLoading: authLoading } = useAuth()
  const [credits, setCredits] = useState<number | null>(null)
  const [isLoading, setIsLoading] = useState<boolean>(true)
  const [isError, setIsError] = useState<boolean>(false)

  const refreshCredits = useCallback(async () => {
    if (!isAuthenticated || authLoading) {
      setIsLoading(false)
      setCredits(null)
      setIsError(false)
      return
    }

    try {
      setIsLoading(true)
      setIsError(false)
      const response = await api.getRemainingCredits()
      setCredits(response.remaining_credits)
    } catch (error) {
      console.error('Failed to fetch credits:', error)
      setIsError(true)
    } finally {
      setIsLoading(false)
    }
  }, [isAuthenticated, authLoading])

  useEffect(() => {
    refreshCredits()
  }, [refreshCredits])

  const value = {
    credits,
    isLoading,
    isError,
    refreshCredits,
  }

  return <CreditsContext.Provider value={value}>{children}</CreditsContext.Provider>
}