import type {
  ApiError, 
  SomeActionRequest, 
  SomeActionResponse, 
  JobStatusResponse,
  User,
  CreditsResponse,
  PaymentLinkRequest,
  PaymentLinkResponse
} from '../types'

const API_BASE = `${process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}/api`

class ApiClient {
  private isRefreshing = false
  private refreshPromise: Promise<string> | null = null

  private async refreshToken(): Promise<string> {
    const refreshToken = localStorage.getItem('refreshToken')
    if (!refreshToken) {
      throw new Error('No refresh token available')
    }

    const response = await fetch(`${API_BASE}/auth/refresh`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ refresh_token: refreshToken }),
    })

    if (!response.ok) {
      localStorage.removeItem('authToken')
      localStorage.removeItem('refreshToken')
      throw new Error('Token refresh failed')
    }

    const data = await response.json()
    localStorage.setItem('authToken', data.access_token)
    if (data.refresh_token) {
      localStorage.setItem('refreshToken', data.refresh_token)
    }
    
    return data.access_token
  }

  private async getValidToken(): Promise<string | null> {
    const token = localStorage.getItem('authToken')
    if (!token) {
      return null
    }
    return token
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {},
    isRetry = false
  ): Promise<T> {
    const url = `${API_BASE}${endpoint}`
    const token = await this.getValidToken()
    const config: RequestInit = {
      headers: {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` }),
        ...options.headers,
      },
      ...options,
    }

    try {
      const response = await fetch(url, config)
      
      if (response.status === 401 && !isRetry) {
        // Token might be expired, try to refresh it
        if (this.isRefreshing) {
          // If already refreshing, wait for the ongoing refresh
          await this.refreshPromise
        } else {
          this.isRefreshing = true
          this.refreshPromise = this.refreshToken()
          try {
            await this.refreshPromise
          } finally {
            this.isRefreshing = false
            this.refreshPromise = null
          }
        }
        
        // Retry the original request with the new token
        return this.request<T>(endpoint, options, true)
      }
      
      if (!response.ok) {
        const errorData: ApiError = await response.json()
        throw new Error(errorData.error || `HTTP ${response.status}`)
      }

      return await response.json()
    } catch (error) {
      if (error instanceof Error) {
        throw error
      }
      throw new Error('Network request failed')
    }
  }

  // Background removal job endpoints
  async submitSomeAction(request: SomeActionRequest): Promise<SomeActionResponse> {
    return this.request<SomeActionResponse>('/jobs/some-action', {
      method: 'POST',
      body: JSON.stringify(request),
    })
  }

  async getJobStatus(jobId: string): Promise<JobStatusResponse> {
    return this.request<JobStatusResponse>(`/jobs/${jobId}/status`)
  }

  async pollJobStatus(jobId: string): Promise<JobStatusResponse> {
    return this.request<JobStatusResponse>(`/jobs/${jobId}/poll`, {
      method: 'POST',
    })
  }

  // Credits endpoint
  async getRemainingCredits(): Promise<CreditsResponse> {
    return this.request<CreditsResponse>('/credits/remaining')
  }

  // Payment endpoints
  async generatePaymentLink(request: PaymentLinkRequest): Promise<PaymentLinkResponse> {
    return this.request<PaymentLinkResponse>('/lava/generate-payment-link', {
      method: 'POST',
      body: JSON.stringify(request),
    })
  }
}

export const api = new ApiClient()

// Helper functions for convenience
export const submitSomeActionJob = async (request: SomeActionRequest) => {
  return api.submitSomeAction(request)
}

export const getJobStatus = async (jobId: string) => {
  return api.getJobStatus(jobId)
}

export const pollJobStatus = async (
  jobId: string, 
  updateCallback?: (jobId: string, updates: any) => void
) => {
  try {
    const result = await api.pollJobStatus(jobId)
    if (updateCallback) {
      updateCallback(jobId, result)
    }
    return result
  } catch (error) {
    console.error('Failed to poll job status:', error)
    throw error
  }
}

class AuthApiClient {
  private getToken(): string | null {
    return localStorage.getItem('authToken')
  }

  private getRefreshToken(): string | null {
    return localStorage.getItem('refreshToken')
  }

  private setToken(token: string): void {
    localStorage.setItem('authToken', token)
  }

  private setRefreshToken(refreshToken: string): void {
    localStorage.setItem('refreshToken', refreshToken)
  }

  private removeTokens(): void {
    localStorage.removeItem('authToken')
    localStorage.removeItem('refreshToken')
  }

  storeTokens(tokenData: { access_token: string; refresh_token?: string; token_type?: string }): void {
    this.setToken(tokenData.access_token)
    if (tokenData.refresh_token) {
      this.setRefreshToken(tokenData.refresh_token)
    }
  }

  isAuthenticated(): boolean {
    return !!this.getToken()
  }

  async refreshToken(): Promise<{ access_token: string; refresh_token?: string; token_type?: string }> {
    const refreshToken = this.getRefreshToken()
    if (!refreshToken) {
      throw new Error('No refresh token available')
    }

    const response = await fetch(`${API_BASE}/auth/refresh`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ refresh_token: refreshToken }),
    })

    if (!response.ok) {
      this.removeTokens()
      throw new Error('Token refresh failed')
    }

    const data = await response.json()
    this.storeTokens(data)
    return data
  }

  async getCurrentUser(): Promise<User> {
    const token = this.getToken()
    if (!token) {
      throw new Error('No auth token')
    }

    try {
      const response = await fetch(`${API_BASE}/auth/me`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      })

      if (response.status === 401) {
        // Try to refresh the token
        try {
          await this.refreshToken()
          // Retry with the new token
          const newToken = this.getToken()
          const retryResponse = await fetch(`${API_BASE}/auth/me`, {
            headers: {
              'Authorization': `Bearer ${newToken}`,
              'Content-Type': 'application/json',
            },
          })
          
          if (!retryResponse.ok) {
            this.removeTokens()
            throw new Error('Unauthorized after token refresh')
          }
          
          return retryResponse.json()
        } catch (refreshError) {
          this.removeTokens()
          throw new Error('Token refresh failed')
        }
      }

      if (!response.ok) {
        throw new Error('Failed to get user')
      }

      return response.json()
    } catch (error) {
      if (error instanceof Error && error.message.includes('Token refresh failed')) {
        throw error
      }
      throw new Error('Failed to get user')
    }
  }

  async getGoogleLoginUrl(): Promise<string> {
    const response = await fetch(`${API_BASE}/auth/google/login`)
    if (!response.ok) {
      throw new Error('Failed to get Google login URL')
    }
    const data = await response.json()
    return data.authorization_url
  }

  async handleGoogleCallback(code: string, state: string): Promise<void> {
    const response = await fetch(`${API_BASE}/auth/google/callback`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ code, state }),
    })

    if (!response.ok) {
      throw new Error('OAuth callback failed')
    }

    const data = await response.json()
    this.storeTokens(data)
  }

  async logout(): Promise<void> {
    const token = this.getToken()
    if (token) {
      try {
        await fetch(`${API_BASE}/auth/logout`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        })
      } catch (error) {
        console.error('Logout request failed:', error)
      }
    }
    this.removeTokens()
  }
}

export const authApi = new AuthApiClient()
