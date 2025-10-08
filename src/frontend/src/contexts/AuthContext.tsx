'use client'

import { createContext, useContext, useState, useEffect } from 'react'
import type { ReactNode } from 'react'
import { authApi } from '../utils/api'
import type { User } from '../types'

interface AuthContextType {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  signIn: () => Promise<void>
  logout: () => Promise<void>
  refreshUser: () => Promise<void>
  handleGoogleCallback?: (tokenData: any) => Promise<void>
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  signIn: async () => {},
  logout: async () => {},
  refreshUser: async () => {},
})

export const useAuth = () => useContext(AuthContext)

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState<boolean>(true)

  const refreshUser = async () => {
    try {
      setIsLoading(true)
      if (authApi.isAuthenticated()) {
        const userData = await authApi.getCurrentUser()
        setUser(userData)
      } else {
        setUser(null)
      }
    } catch (error) {
      console.error('Error getting user data:', error)
      setUser(null)
    } finally {
      setIsLoading(false)
    }
  }

  const signIn = async () => {
    try {
      const loginUrl = await authApi.getGoogleLoginUrl()
      window.location.href = loginUrl
    } catch (error) {
      console.error('Error during sign in:', error)
    }
  }

  const logout = async () => {
    try {
      await authApi.logout()
      setUser(null)
    } catch (error) {
      console.error('Error during logout:', error)
    }
  }

  const handleGoogleCallback = async (tokenData: any) => {
    try {
      // Token is already stored by the callback page, just refresh user data
      await refreshUser()
    } catch (error) {
      console.error('Error handling Google callback:', error)
    }
  }

  useEffect(() => {
    refreshUser()
  }, [])

  const value = {
    user,
    isAuthenticated: !!user,
    isLoading,
    signIn,
    logout,
    refreshUser,
    handleGoogleCallback,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}