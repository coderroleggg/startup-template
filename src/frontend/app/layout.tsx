import './globals.css'
import type { Metadata } from 'next'
import { Providers } from './providers'
import PlausibleProvider from 'next-plausible'

export const dynamic = 'force-dynamic'

export const metadata: Metadata = {
  title: 'Ultra Preview - AI YouTube Thumbnail Editor',
  description: 'Ultra-fast YouTube thumbnail creation powered by AI. Professional results in seconds.',
  icons: {
    icon: [
      { url: '/favicon.ico' },
      { url: '/favicon-16x16.png', sizes: '16x16', type: 'image/png' },
      { url: '/favicon-32x32.png', sizes: '32x32', type: 'image/png' },
    ],
    apple: [
      { url: '/apple-touch-icon.png', sizes: '180x180', type: 'image/png' },
    ],
  },
  manifest: '/site.webmanifest',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <PlausibleProvider domain="example.com" customDomain="https://yourplausible.example.com" trackOutboundLinks taggedEvents>
      <html lang="en">
        <head>
          <link rel="icon" href="/favicon.ico" />
          <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png" />
          <link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png" />
          <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
          <link rel="manifest" href="/site.webmanifest" />
          <meta name="theme-color" content="#1F6FFF" />
        </head>
        <body>
          <Providers>
            {children}
          </Providers>
        </body>
      </html>
    </PlausibleProvider>
  )
}