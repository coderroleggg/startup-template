'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { api } from '../../src/utils/api'
import { useAuth } from '../../src/contexts/AuthContext'
import type { PaymentLinkRequest } from '../../src/types'

type Currency = 'USD' | 'EUR' | 'RUB'

interface CreditPackage {
  id: PaymentLinkRequest['offer_name']
  credits: number
  prices: {
    USD: number
    EUR: number
    RUB: number
  }
  popular?: boolean
  accent: string
  bgGradient: [string, string]
}

const CURRENCY_SYMBOLS = {
  USD: '$',
  EUR: '€',
  RUB: '₽'
}

const CREDIT_PACKAGES: CreditPackage[] = [
  { 
    id: '100_credits', 
    credits: 100, 
    prices: {
      USD: 9.99,
      EUR: 8.59,
      RUB: 819
    },
    accent: '#6D3CF0',
    bgGradient: ['#6D3CF0', '#FFD400']
  },
  { 
    id: '250_credits', 
    credits: 250, 
    prices: {
      USD: 19.99,
      EUR: 17.19,
      RUB: 1649
    },
    popular: true,
    accent: '#1F6FFF',
    bgGradient: ['#1F6FFF', '#00D38D']
  },
  { 
    id: '1000_credits', 
    credits: 1000, 
    prices: {
      USD: 49.99,
      EUR: 42.79,
      RUB: 4099
    },
    accent: '#FF6B00',
    bgGradient: ['#FF6B00', '#FF3B30']
  }
]

// Design tokens - Light theme only
const TOKENS = {
  paper: '#F6F3EE',
  ink: '#0D0D0D',
  grid: '#D9D6CF',
  interface: '#8B8A86',
  blue: '#1F6FFF',
  violet: '#6D3CF0',
  yellow: '#FFD400',
  mint: '#00D38D',
  warning: '#FF6B00',
  danger: '#FF3B30'
}

// Icon components following PosterLab style
function MagicIcon({ className = "w-5 h-5" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className}>
      <path d="M3 12h3m12 0h3M12 3v3m0 12v3M6.5 6.5l2.1 2.1m6.8 6.8l2.1 2.1M17.5 6.5l-2.1 2.1M8.6 15.4L6.5 17.5" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round"/>
      <path d="M9.5 9.5l5 5" stroke="currentColor" strokeWidth="3" strokeLinecap="round"/>
    </svg>
  )
}

function CheckIcon({ className = "w-5 h-5" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className}>
      <path d="M20 6L9 17l-5-5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  )
}

function ArrowLeftIcon({ className = "w-5 h-5" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className}>
      <path d="M19 12H5m0 0l7 7m-7-7l7-7" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  )
}

export default function CreditsPage() {
  const { isAuthenticated, isLoading } = useAuth()
  const router = useRouter()
  const [loading, setLoading] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [selectedCurrency, setSelectedCurrency] = useState<Currency>('USD')

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/login')
    }
  }, [isAuthenticated, isLoading, router])

  const formatPrice = (price: number, currency: Currency): string => {
    const symbol = CURRENCY_SYMBOLS[currency]
    
    if (currency === 'RUB') {
      return `${price}${symbol}`
    } else {
      return `${symbol}${price.toFixed(2)}`
    }
  }

  const handlePurchase = async (packageId: PaymentLinkRequest['offer_name']) => {

    try {
      setLoading(packageId)
      setError(null)
      
      const response = await api.generatePaymentLink({ 
        offer_name: packageId,
        currency: selectedCurrency
      })
      
      // Open payment link in same window
      window.location.href = response.payment_url
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate payment link')
    } finally {
      setLoading(null)
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen w-full flex items-center justify-center" style={{ background: TOKENS.paper }}>
        <div className="text-center">
          <div className="w-12 h-12 border-2 border-t-transparent rounded-full animate-spin mx-auto mb-4" style={{ borderColor: TOKENS.blue }}></div>
          <div className="text-sm font-medium" style={{ color: TOKENS.ink }}>Loading...</div>
        </div>
      </div>
    )
  }

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen w-full flex items-center justify-center" style={{ background: TOKENS.paper }}>
        <div className="text-center font-medium" style={{ color: TOKENS.ink }}>Redirecting to login...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen w-full" style={{ background: TOKENS.paper, color: TOKENS.ink }}>
      {/* Top navigation bar */}
      <header className="sticky top-0 z-30 border-b" style={{ borderColor: TOKENS.grid, background: TOKENS.paper }}>
        <div className="mx-auto max-w-[1400px] px-6 py-4 flex items-center justify-between">
          <Link 
            href="/" 
            className="flex items-center gap-3 hover:opacity-80 transition-all duration-200 hover:-translate-x-1"
          >
            <ArrowLeftIcon className="w-5 h-5" />
            <span className="font-medium text-sm uppercase tracking-wide">Back to Editor</span>
          </Link>
        </div>
      </header>

      <main className="mx-auto max-w-[1400px] px-6 py-12">
        {/* Hero section with poster-style layout */}
        <section className="relative mb-20">
          {/* Large geometric shape - circle */}
          <div 
            className="absolute -right-32 -top-16 w-[400px] h-[400px] rounded-full opacity-20 pointer-events-none"
            style={{ background: '#1F6FFF' }}
          />
          
          {/* Secondary geometric shapes */}
          <div 
            className="absolute left-1/3 top-8 w-24 h-24 opacity-10 pointer-events-none"
            style={{ background: '#FFD400' }}
          />
          <div 
            className="absolute right-1/4 bottom-0 w-16 h-40 opacity-15 pointer-events-none"
            style={{ background: '#6D3CF0' }}
          />
          
          <div className="relative z-10 max-w-4xl">
            <div className="mb-6">
              <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl mb-6" style={{ background: '#1F6FFF' }}>
                <MagicIcon className="w-10 h-10 text-white" />
              </div>
            </div>
            
            <h1 className="text-7xl md:text-8xl font-black tracking-tight uppercase leading-[0.85] mb-6" style={{ fontFamily: 'Bebas Neue, Arial Black, sans-serif' }}>
              Power Up
              <br />
              <span style={{ color: '#1F6FFF' }}>Your Ideas</span>
            </h1>
            
            <p className="text-xl md:text-2xl max-w-2xl leading-relaxed opacity-80 font-medium">
              Credits fuel AI magic. Background removal, style generation, text-to-image creation.
            </p>
            
            {/* Crosshair corner marks - Bauhaus detail */}
            <div className="absolute -top-4 -left-4 w-8 h-8 border-l-2 border-t-2 opacity-30" style={{ borderColor: TOKENS.ink }} />
            <div className="absolute -bottom-4 -right-4 w-8 h-8 border-r-2 border-b-2 opacity-30" style={{ borderColor: TOKENS.ink }} />
          </div>
        </section>

        {/* Error message */}
        {error && (
          <div className="max-w-md mx-auto mb-12 p-6 rounded-2xl border-2" style={{ borderColor: TOKENS.danger, background: '#FFF5F5' }}>
            <p className="text-center font-medium" style={{ color: TOKENS.danger }}>{error}</p>
          </div>
        )}

        {/* Currency selector */}
        <section className="mb-12">
          <div className="max-w-md mx-auto">
            <div className="text-center mb-6">
              <h2 className="text-lg font-bold mb-2" style={{ fontFamily: 'Bebas Neue, Arial Black, sans-serif' }}>
                Choose Currency
              </h2>
              <p className="text-sm opacity-60">Select your preferred payment currency</p>
            </div>
            
            <div className="grid grid-cols-3 gap-4">
              {(['USD', 'EUR', 'RUB'] as Currency[]).map((currency) => (
                <button
                  key={currency}
                  onClick={() => setSelectedCurrency(currency)}
                  className={`p-4 rounded-2xl border-2 transition-all duration-200 hover:scale-105 ${
                    selectedCurrency === currency ? 'scale-105' : ''
                  }`}
                  style={{ 
                    borderColor: selectedCurrency === currency ? TOKENS.blue : TOKENS.grid,
                    background: selectedCurrency === currency ? '#F0F7FF' : '#FFFFFF'
                  }}
                >
                  <div className="text-center">
                    <div className="text-2xl font-black mb-1" style={{ 
                      fontFamily: 'Bebas Neue, Arial Black, sans-serif',
                      color: selectedCurrency === currency ? TOKENS.blue : TOKENS.ink
                    }}>
                      {CURRENCY_SYMBOLS[currency]}
                    </div>
                    <div className="text-sm font-bold uppercase tracking-wider opacity-60">
                      {currency}
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </section>

        {/* Credit packages grid */}
        <section className="mb-20">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {CREDIT_PACKAGES.map((pkg, index) => (
              <div 
                key={pkg.id}
                className={`relative overflow-hidden rounded-3xl border-2 transition-all duration-200 hover:scale-105 hover:shadow-2xl ${
                  pkg.popular ? 'scale-105' : ''
                }`}
                style={{ borderColor: pkg.popular ? pkg.accent : TOKENS.grid }}
              >
                {/* Background gradient */}
                <div 
                  className="absolute inset-0 opacity-5"
                  style={{
                    background: `linear-gradient(135deg, ${pkg.bgGradient[0]} 0%, ${pkg.bgGradient[1]} 100%)`
                  }}
                />
                
                {/* Geometric accent shape */}
                <div 
                  className={`absolute ${index % 2 === 0 ? '-right-12 -top-12' : '-left-12 -bottom-12'} w-32 h-32 ${index === 1 ? 'rounded-full' : ''} opacity-10`}
                  style={{ background: pkg.accent }}
                />

                {/* Popular badge */}
                {pkg.popular && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2 z-10">
                    <div 
                      className="px-6 py-2 rounded-full text-white text-sm font-bold uppercase tracking-wider"
                      style={{ background: pkg.accent }}
                    >
                      Most Popular
                    </div>
                  </div>
                )}
                
                <div 
                  className="relative z-10 p-8 lg:p-10 text-center"
                  style={{ background: '#FFFFFF' }}
                >
                  {/* Credits display */}
                  <div className="mb-4">
                    <div 
                      className="text-6xl font-black leading-none mb-2 tracking-tight"
                      style={{ fontFamily: 'Bebas Neue, Arial Black, sans-serif', color: pkg.accent }}
                    >
                      {pkg.credits.toLocaleString()}
                    </div>
                    <div className="text-sm uppercase tracking-widest font-bold opacity-60">
                      AI Credits
                    </div>
                  </div>
                  
                  {/* Price */}
                  <div className="mb-8">
                    <div className="text-5xl font-black mb-2" style={{ fontFamily: 'Bebas Neue, Arial Black, sans-serif' }}>
                      {formatPrice(pkg.prices[selectedCurrency], selectedCurrency)}
                    </div>
                    <div className="text-xs opacity-50 font-medium">One-time purchase</div>
                  </div>
                  
                  {/* Features */}
                  <div className="space-y-4 mb-10">
                    {[
                      'AI Background Removal',
                      'Text-to-Image Generation', 
                      'AI Layer Editing',
                      'Style Transformations'
                    ].map((feature) => (
                      <div key={feature} className="flex items-center gap-3 text-left">
                        <div className="flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center" style={{ background: pkg.accent }}>
                          <CheckIcon className="w-4 h-4 text-white" />
                        </div>
                        <span className="text-sm font-medium">{feature}</span>
                      </div>
                    ))}
                  </div>
                  
                  {/* Purchase button */}
                  <button
                    onClick={() => handlePurchase(pkg.id)}
                    disabled={loading === pkg.id}
                    className="w-full py-4 px-6 rounded-2xl font-bold text-lg uppercase tracking-wider transition-all duration-200 hover:scale-105 disabled:cursor-not-allowed disabled:opacity-50 disabled:transform-none"
                    style={{ 
                      background: pkg.accent,
                      color: 'white'
                    }}
                  >
                    {loading === pkg.id ? 'Processing...' : 'Purchase Credits'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
        
        {/* Trust indicators */}
        <section className="text-center">
          <div 
            className="max-w-2xl mx-auto p-8 rounded-2xl border"
            style={{ 
              borderColor: TOKENS.grid,
              background: '#FFFFFF'
            }}
          >
            <div className="mb-6">
              <div className="text-2xl font-bold tracking-tight mb-2" style={{ fontFamily: 'Bebas Neue, Arial Black, sans-serif' }}>
                Secure & Transparent
              </div>
              <div className="text-sm opacity-60 font-mono uppercase tracking-widest">
                Payment Processing
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm">
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full" style={{ background: TOKENS.mint }} />
                <span>Secure payment via Lava</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full" style={{ background: TOKENS.mint }} />
                <span>Credits never expire</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full" style={{ background: TOKENS.mint }} />
                <span>Instant activation</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full" style={{ background: TOKENS.mint }} />
                <span>Full transparency</span>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}