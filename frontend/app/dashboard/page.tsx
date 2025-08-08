'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import DashboardLayout from '@/components/layout/DashboardLayout'
import StockCard from '@/components/stocks/StockCard'
import { ChartBar, TrendingUp, Sparkles, Lock, Settings } from 'lucide-react'

// Mock data - will be replaced with real API calls
const mockReport = {
  symbol: 'NVDA',
  companyName: 'NVIDIA Corporation',
  currentPrice: 482.37,
  priceChange: 12.45,
  priceChangePercent: 2.65,
  aiSentiment: 'BUY' as const,
  confidenceScore: 87,
  keyFactors: [
    'AI chip demand surge exceeding supply',
    'Datacenter revenue growth +40% QoQ',
    'Strong technical breakout above resistance',
  ],
  volume: '45.2M',
  marketCap: '$1.2T',
  peRatio: 65.3,
}


export default function DashboardPage() {
  const [loading, setLoading] = useState(true)
  const [report, setReport] = useState<typeof mockReport | null>(null)
  const router = useRouter()

  useEffect(() => {
    // Simulate API call
    setTimeout(() => {
      setReport(mockReport)
      setLoading(false)
    }, 1000)
  }, [])

  const handleViewReport = () => {
    // Navigate to full report
    window.location.href = `/reports/${report?.symbol}`
  }

  return (
    <DashboardLayout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="heading-2 mb-2">Today&apos;s AI Report</h1>
          <p className="text-zorro-gray-400">
            {new Date().toLocaleDateString('en-US', { 
              weekday: 'long', 
              year: 'numeric', 
              month: 'long', 
              day: 'numeric' 
            })}
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {loading ? (
              <div className="card-base p-6">
                <div className="shimmer h-8 w-32 mb-4 rounded" />
                <div className="shimmer h-12 w-48 mb-4 rounded" />
                <div className="shimmer h-20 w-full rounded" />
              </div>
            ) : report ? (
              <>
                <StockCard {...report} onViewReport={handleViewReport} />
                
                {/* Pro Upgrade CTA */}
                <div className="bg-gradient-to-br from-zorro-green/10 to-zorro-green/5 rounded-xl p-6 border border-zorro-green/30">
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <div className="flex items-center gap-2 mb-2">
                        <Sparkles className="w-5 h-5 text-zorro-green" />
                        <h3 className="heading-5 text-white">Upgrade to Pro</h3>
                        <span className="px-2 py-0.5 bg-zorro-green/20 text-zorro-green text-xs rounded-full font-semibold">BETA</span>
                      </div>
                      <p className="text-2xl font-bold text-white mb-1">$5.99<span className="text-sm font-normal text-zorro-gray-400">/month</span></p>
                    </div>
                    <Lock className="w-5 h-5 text-zorro-gray-500" />
                  </div>
                  
                  <p className="text-sm text-zorro-gray-300 mb-4">
                    Track your entire portfolio with real-time insights
                  </p>
                  
                  <ul className="space-y-2 mb-6">
                    <li className="flex items-start gap-2 text-sm text-zorro-gray-200">
                      <span className="text-zorro-green mt-0.5">✓</span>
                      <span>Link your brokerage account (Robinhood, E*TRADE, TD Ameritrade)</span>
                    </li>
                    <li className="flex items-start gap-2 text-sm text-zorro-gray-200">
                      <span className="text-zorro-green mt-0.5">✓</span>
                      <span>Track unlimited stock symbols</span>
                    </li>
                    <li className="flex items-start gap-2 text-sm text-zorro-gray-200">
                      <span className="text-zorro-green mt-0.5">✓</span>
                      <span>Portfolio performance analytics</span>
                    </li>
                    <li className="flex items-start gap-2 text-sm text-zorro-gray-200">
                      <span className="text-zorro-green mt-0.5">✓</span>
                      <span>Personalized AI recommendations for your holdings</span>
                    </li>
                  </ul>
                  
                  <button 
                    onClick={() => alert('Thanks for your interest! Pro features coming soon.')}
                    className="w-full btn-base btn-primary py-3 px-6 flex items-center justify-center gap-2 group"
                  >
                    <Sparkles className="w-4 h-4" />
                    Join Beta Waitlist
                  </button>
                  
                  <p className="text-xs text-zorro-gray-500 mt-3 text-center italic">
                    Be among the first to access Pro features
                  </p>
                </div>
              </>
            ) : (
              <div className="card-base p-6 text-center">
                <p className="text-zorro-gray-400">No report available for today</p>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Quick Actions */}
            <div className="card-base p-6">
              <h3 className="heading-5 mb-4">Quick Actions</h3>
              <div className="space-y-3">
                <button 
                  onClick={() => router.push('/reports')}
                  className="w-full btn-base btn-secondary py-2.5 px-4 text-left flex items-center justify-between hover:border-zorro-green transition-all"
                >
                  <span>View All Reports</span>
                  <ChartBar className="w-4 h-4" />
                </button>
                <button 
                  onClick={() => router.push('/settings')}
                  className="w-full btn-base btn-secondary py-2.5 px-4 text-left flex items-center justify-between hover:border-zorro-green transition-all"
                >
                  <span>Change Stock</span>
                  <TrendingUp className="w-4 h-4" />
                </button>
                <button 
                  onClick={() => router.push('/settings')}
                  className="w-full btn-base btn-ghost py-2.5 px-4 text-left flex items-center justify-between hover:border-zorro-gray-500 transition-all"
                >
                  <span>Settings</span>
                  <Settings className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* Community CTA */}
            <div className="bg-gradient-to-br from-[#5865F2]/20 to-[#5865F2]/5 rounded-xl p-6 border border-[#5865F2]/30">
              <h3 className="heading-5 mb-2">Join the Community</h3>
              <p className="text-sm text-zorro-gray-300 mb-4">
                Connect with fellow investors on Discord
              </p>
              <a
                href={process.env.NEXT_PUBLIC_DISCORD_INVITE_URL || '#'}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 text-[#5865F2] hover:text-[#6874F3] transition-colors text-sm font-semibold"
              >
                Join Discord
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                </svg>
              </a>
            </div>

            {/* Email Status */}
            <div className="card-base p-6">
              <h3 className="heading-5 mb-4">Email Delivery</h3>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-zorro-gray-300">Status</span>
                <span className="px-2 py-1 bg-zorro-green/20 text-zorro-green text-xs rounded-full">
                  Active
                </span>
              </div>
              <p className="text-sm text-zorro-gray-400">
                Daily at 8:00 AM EST
              </p>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  )
}