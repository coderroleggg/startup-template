'use client'

import Link from 'next/link'
import dynamicImport from 'next/dynamic'
import { useState } from 'react'
import { useRouter } from 'next/navigation'
import UltraPreviewHeader from '../src/components/UltraPreviewHeader'
import { useAuth } from '../src/contexts/AuthContext'

export const dynamic = 'force-dynamic'

const AuthButton = dynamicImport(() => import('../src/components/AuthButton'), { ssr: false })

export default function HomePage() {
  const { isAuthenticated } = useAuth()
  const [isExploding, setIsExploding] = useState(false)
  const router = useRouter()

  const handleGetStartedClick = (e: React.MouseEvent) => {
    e.preventDefault()
    setIsExploding(true)
    
    setTimeout(() => {
      const destination = isAuthenticated ? "/projects" : "/login"
      router.push(destination)
    }, 1700)
  }

  return (
    <div className="min-h-screen bg-[#F6F3EE] text-[#0D0D0D] font-sans">
      {/* Navigation */}
      <UltraPreviewHeader rightContent={<AuthButton />} />

      {/* Hero Section */}
      <section className="relative overflow-hidden min-h-[90vh] flex items-center justify-center">
        {/* Gradient Background */}
        <div
          className="absolute inset-0"
          style={{
            background: 'linear-gradient(135deg, #1F6FFF 0%, #FFD400 100%)'
          }}
        ></div>

        {/* Geometric Circle Accent */}
        <div
          className="absolute -right-32 -top-32 w-[600px] h-[600px] rounded-full opacity-80"
          style={{ background: '#6D3CF0' }}
        ></div>

        {/* Paper Texture Overlay */}
        <div
          className="absolute inset-0 pointer-events-none opacity-30"
          style={{
            backgroundImage: `url('data:image/svg+xml;utf8,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" stitchTiles="stitch"/></filter><rect width="100%" height="100%" filter="url(#noise)" opacity="0.4"/></svg>`)}')`
          }}
        ></div>

        {/* Hero Content */}
        <div className="relative z-10 max-w-5xl mx-auto px-6 text-center">
          <div className="relative inline-block mb-6" style={{ minHeight: isExploding ? '350px' : 'auto' }}>
            <img
              src="/explosion.jpeg"
              alt="MAKE IT POP - Click-worthy thumbnail editor"
              className={`max-w-full h-auto mx-auto spam-vibrate ${isExploding ? 'explosion-zoom' : ''}`}
              style={{
                width: '600px',
                maxWidth: '90vw',
                height: 'auto',
                filter: 'drop-shadow(8px 8px 0px rgba(0,0,0,0.3))',
              }}
            />
{!isExploding && (
            <button
              onClick={handleGetStartedClick}
              className="w-full sm:w-auto absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 inline-flex items-center justify-center gap-3 bg-white text-[#0D0D0D] px-10 py-4 rounded-xl font-bold uppercase tracking-wide text-lg border-2 border-[#0D0D0D] hover:bg-[#0D0D0D] hover:text-white transition-all duration-200 transform hover:scale-105 shadow-lg hover:shadow-xl cursor-pointer"
              style={{ height: '56px' }}
            >
              GET STARTED
            </button>
            )}
          </div>
          <style jsx>{`
            @keyframes spam-shake {
              0%, 100% { transform: translate(0, 0) rotate(0deg) scale(1); }
              10% { transform: translate(-2px, -1px) rotate(-0.5deg) scale(1.02); }
              20% { transform: translate(2px, 1px) rotate(0.5deg) scale(0.98); }
              30% { transform: translate(-1px, 2px) rotate(-0.3deg) scale(1.03); }
              40% { transform: translate(1px, -1px) rotate(0.3deg) scale(0.97); }
              50% { transform: translate(-2px, 1px) rotate(-0.2deg) scale(1.01); }
              60% { transform: translate(2px, -2px) rotate(0.2deg) scale(0.99); }
              70% { transform: translate(-1px, -1px) rotate(-0.4deg) scale(1.02); }
              80% { transform: translate(1px, 2px) rotate(0.4deg) scale(0.98); }
              90% { transform: translate(-2px, -2px) rotate(-0.1deg) scale(1.01); }
            }
            
            @keyframes explosion-zoom {
              0% {
                transform: translate(0, 0) rotate(0deg) scale(1);
                position: relative;
              }
              1% {
                position: fixed;
                top: 50%;
                left: 50%;
                z-index: 9999;
                transform: translate(-50%, -50%) rotate(0deg) scale(1);
              }
              100% {
                position: fixed;
                top: 50%;
                left: 50%;
                z-index: 9999;
                transform: translate(-50%, -50%) rotate(360deg) scale(8);
                width: 200vw;
                height: 200vh;
                max-width: none;
              }
            }
            
            .spam-vibrate {
              animation: spam-shake 0.8s infinite ease-in-out;
            }
            .spam-vibrate:hover {
              animation: spam-shake 0.3s infinite ease-in-out;
            }
            .explosion-zoom {
              animation: explosion-zoom 1.7s ease-in-out forwards !important;
              z-index: 9999;
            }
            .spam-button {
              animation: spam-shake 1.2s infinite ease-in-out;
              animation-delay: 0.2s;
            }
            .spam-button:hover {
              animation: spam-shake 0.5s infinite ease-in-out;
            }
          `}</style>

          <p className="text-xl md:text-2xl font-medium text-[#0D0D0D] mb-12 max-w-3xl mx-auto leading-relaxed">
            Ultra-fast YouTube thumbnail creation powered by AI. Professional results in seconds.
          </p>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-black uppercase tracking-tight mb-4" style={{ fontFamily: 'system-ui, -apple-system, sans-serif', fontWeight: 900 }}>
              Professional Tools
            </h2>
            <p className="text-xl text-[#8B8A86] max-w-2xl mx-auto">
              Everything you need to create YouTube thumbnails that get clicks
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {/* AI Generate Feature */}
            <div className="group p-8 bg-white rounded-2xl border border-[#D9D6CF] hover:border-[#1F6FFF] transition-all duration-200 transform hover:scale-105 hover:shadow-xl">
              <div className="w-16 h-16 rounded-2xl bg-[#1F6FFF] flex items-center justify-center text-white mb-6 group-hover:scale-110 transition-transform duration-200">
                <svg className="w-8 h-8" viewBox="0 0 24 24" fill="none">
                  <path d="M3 12h3m12 0h3M12 3v3m0 12v3M6.5 6.5l2.1 2.1m6.8 6.8l2.1 2.1M17.5 6.5l-2.1 2.1M8.6 15.4L6.5 17.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                  <path d="M9.5 9.5l5 5" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
                </svg>
              </div>
              <h3 className="font-bold text-xl mb-3 text-[#0D0D0D]">AI Generate</h3>
              <p className="text-[#8B8A86] leading-relaxed">Create thumbnails from text prompts with advanced AI models</p>
            </div>

            {/* Background Removal Feature */}
            <div className="group p-8 bg-white rounded-2xl border border-[#D9D6CF] hover:border-[#6D3CF0] transition-all duration-200 transform hover:scale-105 hover:shadow-xl">
              <div className="w-16 h-16 rounded-2xl bg-[#6D3CF0] flex items-center justify-center text-white mb-6 group-hover:scale-110 transition-transform duration-200">
                <svg className="w-8 h-8" viewBox="0 0 24 24" fill="none">
                  <path d="M4 20l4.5-1 9.8-9.8a2.1 2.1 0 10-3-3L5.5 16 4 20z" stroke="currentColor" strokeWidth="2" />
                </svg>
              </div>
              <h3 className="font-bold text-xl mb-3 text-[#0D0D0D]">Smart Editing</h3>
              <p className="text-[#8B8A86] leading-relaxed">Remove backgrounds and apply effects with precision AI</p>
            </div>

            {/* Vector Text Feature */}
            <div className="group p-8 bg-white rounded-2xl border border-[#D9D6CF] hover:border-[#FFD400] transition-all duration-200 transform hover:scale-105 hover:shadow-xl">
              <div className="w-16 h-16 rounded-2xl bg-[#FFD400] flex items-center justify-center text-[#0D0D0D] mb-6 group-hover:scale-110 transition-transform duration-200">
                <svg className="w-8 h-8" viewBox="0 0 24 24" fill="none">
                  <path d="M4 6h16M12 6v12m-6 0h12" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                </svg>
              </div>
              <h3 className="font-bold text-xl mb-3 text-[#0D0D0D]">Vector Text</h3>
              <p className="text-[#8B8A86] leading-relaxed">Add bold headlines with gradients, outlines, and effects</p>
            </div>

            {/* Export Feature */}
            <div className="group p-8 bg-white rounded-2xl border border-[#D9D6CF] hover:border-[#00D38D] transition-all duration-200 transform hover:scale-105 hover:shadow-xl">
              <div className="w-16 h-16 rounded-2xl bg-[#00D38D] flex items-center justify-center text-white mb-6 group-hover:scale-110 transition-transform duration-200">
                <svg className="w-8 h-8" viewBox="0 0 24 24" fill="none">
                  <path d="M12 3v10m0 0l-3-3m3 3l3-3M5 14v4a2 2 0 002 2h10a2 2 0 002-2v-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </div>
              <h3 className="font-bold text-xl mb-3 text-[#0D0D0D]">Export Ready</h3>
              <p className="text-[#8B8A86] leading-relaxed">Perfect 1280×720 format for YouTube thumbnails</p>
            </div>
          </div>
        </div>
      </section>

      {/* Bottom CTA Section */}
      <section className="py-20 px-6 bg-[#0D0D0D] text-white relative overflow-hidden">
        {/* Geometric Background Elements */}
        <div className="absolute -left-20 -bottom-20 w-80 h-80 rounded-full bg-[#1F6FFF] opacity-20"></div>
        <div className="absolute -right-32 -top-32 w-96 h-96 rounded-full bg-[#FFD400] opacity-10"></div>

        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <h2 className="text-5xl md:text-6xl font-black uppercase tracking-tight mb-6" style={{ fontFamily: 'system-ui, -apple-system, sans-serif', fontWeight: 900 }}>
            Start Creating
          </h2>
          <p className="text-xl text-gray-300 mb-10 max-w-2xl mx-auto">
            Join creators making thumbnails that stand out. No design experience needed.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/projects"
              className="inline-flex items-center justify-center gap-3 bg-[#1F6FFF] text-white px-10 py-4 rounded-xl font-bold uppercase tracking-wide text-lg hover:bg-[#0D5FEF] transition-all duration-200 transform hover:scale-105 shadow-xl"
              style={{ height: '56px' }}
            >
              <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none">
                <path d="M3 12h3m12 0h3M12 3v3m0 12v3M6.5 6.5l2.1 2.1m6.8 6.8l2.1 2.1M17.5 6.5l-2.1 2.1M8.6 15.4L6.5 17.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                <path d="M9.5 9.5l5 5" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
              </svg>
              Try Free Now
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}