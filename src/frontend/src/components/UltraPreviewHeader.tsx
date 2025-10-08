'use client'

import Link from 'next/link'
import Image from 'next/image'
import { type ReactNode } from 'react'

// Ultra Preview design tokens
const TOKENS = {
  paper: "#F6F3EE",
  ink: "#0D0D0D", 
  grid: "#D9D6CF",
  blue: "#1F6FFF",
}

interface UltraPreviewHeaderProps {
  rightContent?: ReactNode
}

export default function UltraPreviewHeader({ rightContent }: UltraPreviewHeaderProps) {
  return (
    <nav className="sticky top-0 z-30 border-b" style={{ borderColor: TOKENS.grid, background: TOKENS.paper }}>
      <div className="max-w-7xl mx-auto px-6 py-2 flex justify-between items-center">
        <div className="flex items-center gap-2">
          <div className="w-16 h-16 rounded-lg overflow-hidden">
            <Image
              src="/android-chrome-192x192.png"
              alt="Ultra Preview Logo"
              width={64}
              height={64}
              className="w-full h-full object-contain"
            />
          </div>
          <Link href="/" className="text-lg font-bold" style={{ color: TOKENS.ink }}>
            Ultra Preview
          </Link>
        </div>
        {rightContent && (
          <div className="flex items-center gap-4">
            {rightContent}
          </div>
        )}
      </div>
    </nav>
  )
}