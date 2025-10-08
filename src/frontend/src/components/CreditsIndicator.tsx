'use client'

import Link from 'next/link'
import { useCredits } from '../contexts/CreditsContext'

const DESIGN_TOKENS = {
  colors: {
    paper: '#F6F3EE',
    ink: '#0D0D0D',
    grid: '#D9D6CF',
    blue: '#1F6FFF',
    yellow: '#FFD400',
    warning: '#FF6B00',
    danger: '#FF3B30'
  },
  radius: '12px',
  spacing: {
    xs: '4px',
    sm: '8px',
    md: '12px',
    lg: '16px'
  },
  transitions: {
    standard: '180ms cubic-bezier(0.4, 0, 0.2, 1)'
  }
}

const LoadingSpinner = () => (
  <div
    style={{
      width: '16px',
      height: '16px',
      border: `2px solid ${DESIGN_TOKENS.colors.grid}`,
      borderTop: `2px solid ${DESIGN_TOKENS.colors.ink}`,
      borderRadius: '50%',
      animation: 'spin 1s linear infinite'
    }}
  />
)

const WarningIcon = ({ color }: { color: string }) => (
  <svg
    width="16"
    height="16"
    fill="none"
    stroke={color}
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
    viewBox="0 0 24 24"
    style={{ flexShrink: 0 }}
  >
    <path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
    <line x1="12" y1="9" x2="12" y2="13" />
    <line x1="12" y1="17" x2="12.01" y2="17" />
  </svg>
)

const CreditIcon = ({ color }: { color: string }) => (
  <svg
    width="16"
    height="16"
    fill="none"
    stroke={color}
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
    viewBox="0 0 24 24"
    style={{ flexShrink: 0 }}
  >
    <circle cx="12" cy="12" r="9" />
    <path d="M12 8v8" />
    <path d="M8 12h8" />
  </svg>
)

export const CreditsIndicator = () => {
  const { credits, isLoading, isError } = useCredits()

  const baseStyle = {
    display: 'inline-flex',
    alignItems: 'center',
    gap: DESIGN_TOKENS.spacing.sm,
    padding: `${DESIGN_TOKENS.spacing.sm} ${DESIGN_TOKENS.spacing.md}`,
    borderRadius: DESIGN_TOKENS.radius,
    fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, sans-serif',
    fontSize: '13px',
    fontWeight: 500,
    lineHeight: 1.4,
    transition: `all ${DESIGN_TOKENS.transitions.standard}`,
    cursor: 'pointer',
    userSelect: 'none',
    textDecoration: 'none'
  }

  if (isLoading) {
    return (
      <>
        <style>
          {`
            @keyframes spin { to { transform: rotate(360deg); } }
            .credits-indicator:hover {
              transform: translateY(-1px);
              box-shadow: 0 4px 8px rgba(0, 0, 0, 0.08);
            }
          `}
        </style>
        <Link
          href="/credits"
          style={{
            ...baseStyle,
            backgroundColor: DESIGN_TOKENS.colors.paper,
            border: `1px solid ${DESIGN_TOKENS.colors.grid}`,
            color: DESIGN_TOKENS.colors.ink
          }}
          className="credits-indicator"
        >
          <LoadingSpinner />
          <span>Loading credits...</span>
        </Link>
      </>
    )
  }

  if (isError || credits === null) {
    return (
      <Link
        href="/credits"
        style={{
          ...baseStyle,
          backgroundColor: '#FFF5F5',
          border: `1px solid ${DESIGN_TOKENS.colors.danger}20`,
          color: DESIGN_TOKENS.colors.danger
        }}
        className="credits-indicator"
      >
        <WarningIcon color={DESIGN_TOKENS.colors.danger} />
        <span>Credits unavailable</span>
      </Link>
    )
  }

  const isLow = credits < 5
  const isCritical = credits < 2

  const getStatusStyle = () => {
    if (isCritical) {
      return {
        backgroundColor: '#FFF5F5',
        border: `1px solid ${DESIGN_TOKENS.colors.danger}20`,
        color: DESIGN_TOKENS.colors.danger,
        iconColor: DESIGN_TOKENS.colors.danger
      }
    }
    
    if (isLow) {
      return {
        backgroundColor: '#FFFBF0',
        border: `1px solid ${DESIGN_TOKENS.colors.warning}20`,
        color: DESIGN_TOKENS.colors.warning,
        iconColor: DESIGN_TOKENS.colors.warning
      }
    }

    return {
      backgroundColor: DESIGN_TOKENS.colors.paper,
      border: `1px solid ${DESIGN_TOKENS.colors.blue}20`,
      color: DESIGN_TOKENS.colors.blue,
      iconColor: DESIGN_TOKENS.colors.blue
    }
  }

  const statusStyle = getStatusStyle()

  return (
    <>
      <style>
        {`
          @keyframes spin { to { transform: rotate(360deg); } }
          .credits-indicator:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.08);
          }
        `}
      </style>
      <Link
        href="/credits"
        style={{
          ...baseStyle,
          backgroundColor: statusStyle.backgroundColor,
          border: statusStyle.border,
          color: statusStyle.color
        }}
        className="credits-indicator"
        role="status"
        aria-label={`${credits} credits remaining`}
      >
        <CreditIcon color={statusStyle.iconColor} />
        <span>
          {credits} credit{credits !== 1 ? 's' : ''}
        </span>
      </Link>
    </>
  )
}