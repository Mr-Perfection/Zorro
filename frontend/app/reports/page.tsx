'use client'

import { useState } from 'react'
import DashboardLayout from '@/components/layout/DashboardLayout'
import StockCard from '@/components/stocks/StockCard'
import { CalendarDays, Filter, ChevronLeft, ChevronRight } from 'lucide-react'

// Mock data - will be replaced with real API
const mockReports = [
  {
    id: '1',
    date: '2024-12-20',
    symbol: 'NVDA',
    companyName: 'NVIDIA Corporation',
    currentPrice: 482.37,
    priceChange: 12.45,
    priceChangePercent: 2.65,
    aiSentiment: 'BUY' as const,
    confidenceScore: 87,
    keyFactors: [
      'AI chip demand surge',
      'Strong datacenter growth',
      'Technical breakout',
    ],
  },
  {
    id: '2',
    date: '2024-12-19',
    symbol: 'NVDA',
    companyName: 'NVIDIA Corporation',
    currentPrice: 469.92,
    priceChange: -5.23,
    priceChangePercent: -1.10,
    aiSentiment: 'HOLD' as const,
    confidenceScore: 62,
    keyFactors: [
      'Market consolidation',
      'Profit taking activity',
      'Support level holding',
    ],
  },
  {
    id: '3',
    date: '2024-12-18',
    symbol: 'NVDA',
    companyName: 'NVIDIA Corporation',
    currentPrice: 475.15,
    priceChange: 8.73,
    priceChangePercent: 1.87,
    aiSentiment: 'BUY' as const,
    confidenceScore: 78,
    keyFactors: [
      'Positive analyst updates',
      'Strong volume surge',
      'Bullish momentum',
    ],
  },
  {
    id: '4',
    date: '2024-12-17',
    symbol: 'NVDA',
    companyName: 'NVIDIA Corporation',
    currentPrice: 466.42,
    priceChange: -8.91,
    priceChangePercent: -1.87,
    aiSentiment: 'SELL' as const,
    confidenceScore: 71,
    keyFactors: [
      'Overbought conditions',
      'Resistance at key level',
      'Profit taking signal',
    ],
  },
  {
    id: '5',
    date: '2024-12-10',
    symbol: 'NVDA',
    companyName: 'NVIDIA Corporation',
    currentPrice: 455.23,
    priceChange: 3.45,
    priceChangePercent: 0.76,
    aiSentiment: 'HOLD' as const,
    confidenceScore: 65,
    keyFactors: [
      'Consolidation phase',
      'Waiting for catalyst',
      'Mixed signals',
    ],
  },
  {
    id: '6',
    date: '2024-11-15',
    symbol: 'NVDA',
    companyName: 'NVIDIA Corporation',
    currentPrice: 440.10,
    priceChange: 15.67,
    priceChangePercent: 3.69,
    aiSentiment: 'BUY' as const,
    confidenceScore: 82,
    keyFactors: [
      'Earnings beat expectations',
      'Strong guidance',
      'AI revenue growth',
    ],
  },
  {
    id: '7',
    date: '2024-10-20',
    symbol: 'NVDA',
    companyName: 'NVIDIA Corporation',
    currentPrice: 425.55,
    priceChange: -10.22,
    priceChangePercent: -2.35,
    aiSentiment: 'SELL' as const,
    confidenceScore: 69,
    keyFactors: [
      'Market correction',
      'Profit taking',
      'Valuation concerns',
    ],
  },
]

const ITEMS_PER_PAGE = 5

type DateRange = 'all' | '7days' | '30days' | '90days' | 'custom'

export default function ReportsPage() {
  const [selectedFilter, setSelectedFilter] = useState<'all' | 'buy' | 'sell' | 'hold'>('all')
  const [dateRange, setDateRange] = useState<DateRange>('all')
  const [showCustomDatePicker, setShowCustomDatePicker] = useState(false)
  const [customStartDate, setCustomStartDate] = useState('')
  const [customEndDate, setCustomEndDate] = useState('')
  const [currentPage, setCurrentPage] = useState(1)

  const getFilteredReports = () => {
    let reports = [...mockReports]
    
    // Filter by sentiment
    if (selectedFilter !== 'all') {
      reports = reports.filter(report => 
        report.aiSentiment.toLowerCase() === selectedFilter
      )
    }
    
    // Filter by date range
    const now = new Date()
    const reportDate = (report: typeof mockReports[0]) => new Date(report.date)
    
    switch (dateRange) {
      case '7days':
        const sevenDaysAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
        reports = reports.filter(report => reportDate(report) >= sevenDaysAgo)
        break
      case '30days':
        const thirtyDaysAgo = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000)
        reports = reports.filter(report => reportDate(report) >= thirtyDaysAgo)
        break
      case '90days':
        const ninetyDaysAgo = new Date(now.getTime() - 90 * 24 * 60 * 60 * 1000)
        reports = reports.filter(report => reportDate(report) >= ninetyDaysAgo)
        break
      case 'custom':
        if (customStartDate && customEndDate) {
          const startDate = new Date(customStartDate)
          const endDate = new Date(customEndDate)
          reports = reports.filter(report => {
            const date = reportDate(report)
            return date >= startDate && date <= endDate
          })
        }
        break
      case 'all':
      default:
        // No date filtering
        break
    }
    
    return reports
  }
  
  const filteredReports = getFilteredReports()

  // Pagination
  const totalPages = Math.ceil(filteredReports.length / ITEMS_PER_PAGE)
  const startIndex = (currentPage - 1) * ITEMS_PER_PAGE
  const endIndex = startIndex + ITEMS_PER_PAGE
  const paginatedReports = filteredReports.slice(startIndex, endIndex)

  const handlePageChange = (page: number) => {
    setCurrentPage(page)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const stats = {
    totalReports: mockReports.length,
    buySignals: mockReports.filter(r => r.aiSentiment === 'BUY').length,
    sellSignals: mockReports.filter(r => r.aiSentiment === 'SELL').length,
  }

  return (
    <DashboardLayout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="heading-2 mb-2">Report Archive</h1>
          <p className="text-zorro-gray-400">
            View your historical AI analysis reports
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="card-base p-4">
            <p className="metric-label">Total Reports</p>
            <p className="text-2xl font-bold text-white mt-1">{stats.totalReports}</p>
          </div>
          <div className="card-base p-4">
            <p className="metric-label">Buy Signals</p>
            <p className="text-2xl font-bold text-zorro-green mt-1">{stats.buySignals}</p>
          </div>
          <div className="card-base p-4">
            <p className="metric-label">Sell Signals</p>
            <p className="text-2xl font-bold text-zorro-red mt-1">{stats.sellSignals}</p>
          </div>
        </div>

        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-4 mb-6">
          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-zorro-gray-400" />
            <span className="text-sm text-zorro-gray-400">Filter:</span>
            <div className="flex gap-2">
              {(['all', 'buy', 'sell', 'hold'] as const).map((filter) => (
                <button
                  key={filter}
                  onClick={() => setSelectedFilter(filter)}
                  className={`
                    px-3 py-1 rounded-lg text-sm font-medium transition-all
                    ${selectedFilter === filter
                      ? 'bg-zorro-green text-black'
                      : 'bg-zorro-black-400 text-zorro-gray-400 hover:text-white'
                    }
                  `}
                >
                  {filter.charAt(0).toUpperCase() + filter.slice(1)}
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-2">
            <CalendarDays className="w-4 h-4 text-zorro-gray-400" />
            <span className="text-sm text-zorro-gray-400">Date:</span>
            <div className="flex gap-2">
              {(['all', '7days', '30days', '90days', 'custom'] as const).map((range) => (
                <button
                  key={range}
                  onClick={() => {
                    setDateRange(range)
                    if (range === 'custom') {
                      setShowCustomDatePicker(true)
                    } else {
                      setShowCustomDatePicker(false)
                    }
                    setCurrentPage(1)
                  }}
                  className={`
                    px-3 py-1 rounded-lg text-sm font-medium transition-all
                    ${dateRange === range
                      ? 'bg-zorro-green text-black'
                      : 'bg-zorro-black-400 text-zorro-gray-400 hover:text-white'
                    }
                  `}
                >
                  {range === 'all' && 'All Time'}
                  {range === '7days' && 'Last 7 Days'}
                  {range === '30days' && 'Last 30 Days'}
                  {range === '90days' && 'Last 90 Days'}
                  {range === 'custom' && 'Custom'}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Custom Date Picker */}
        {showCustomDatePicker && (
          <div className="bg-zorro-black-400 rounded-lg p-4 border border-zorro-gray-700 mb-6">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <label htmlFor="start-date" className="text-sm text-zorro-gray-400">From:</label>
                <input
                  id="start-date"
                  type="date"
                  value={customStartDate}
                  onChange={(e) => {
                    setCustomStartDate(e.target.value)
                    setCurrentPage(1)
                  }}
                  className="bg-zorro-black-500 text-white px-3 py-1 rounded-lg border border-zorro-gray-700 text-sm"
                />
              </div>
              <div className="flex items-center gap-2">
                <label htmlFor="end-date" className="text-sm text-zorro-gray-400">To:</label>
                <input
                  id="end-date"
                  type="date"
                  value={customEndDate}
                  onChange={(e) => {
                    setCustomEndDate(e.target.value)
                    setCurrentPage(1)
                  }}
                  className="bg-zorro-black-500 text-white px-3 py-1 rounded-lg border border-zorro-gray-700 text-sm"
                />
              </div>
              <button
                onClick={() => setShowCustomDatePicker(false)}
                className="ml-auto text-zorro-gray-400 hover:text-white transition-colors"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        )}

        {/* Reports List */}
        <div className="space-y-4">
          {paginatedReports.map((report) => (
            <div key={report.id} className="flex flex-col sm:flex-row gap-4">
              {/* Date Badge */}
              <div className="sm:w-32 flex-shrink-0">
                <div className="card-base p-3 text-center">
                  <p className="text-xs text-zorro-gray-500 uppercase">
                    {new Date(report.date).toLocaleDateString('en-US', { weekday: 'short' })}
                  </p>
                  <p className="text-lg font-bold text-white">
                    {new Date(report.date).getDate()}
                  </p>
                  <p className="text-xs text-zorro-gray-400">
                    {new Date(report.date).toLocaleDateString('en-US', { month: 'short' })}
                  </p>
                </div>
              </div>

              {/* Report Card */}
              <div className="flex-1">
                <StockCard
                  {...report}
                  isCompact={true}
                  onViewReport={() => window.location.href = `/reports/${report.id}`}
                />
              </div>
            </div>
          ))}
        </div>

        {filteredReports.length === 0 && (
          <div className="text-center py-12">
            <p className="text-zorro-gray-500">No reports found for the selected filters</p>
          </div>
        )}

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex items-center justify-center gap-2 mt-8">
            <button
              onClick={() => handlePageChange(currentPage - 1)}
              disabled={currentPage === 1}
              className="p-2 rounded-lg bg-zorro-black-400 border border-zorro-gray-700 disabled:opacity-50 disabled:cursor-not-allowed hover:bg-zorro-black-300 transition-colors"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            
            <div className="flex gap-1">
              {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => (
                <button
                  key={page}
                  onClick={() => handlePageChange(page)}
                  className={`
                    px-3 py-1 rounded-lg transition-all
                    ${currentPage === page
                      ? 'bg-zorro-green text-black font-semibold'
                      : 'bg-zorro-black-400 text-zorro-gray-400 hover:text-white hover:bg-zorro-black-300 border border-zorro-gray-700'
                    }
                  `}
                >
                  {page}
                </button>
              ))}
            </div>
            
            <button
              onClick={() => handlePageChange(currentPage + 1)}
              disabled={currentPage === totalPages}
              className="p-2 rounded-lg bg-zorro-black-400 border border-zorro-gray-700 disabled:opacity-50 disabled:cursor-not-allowed hover:bg-zorro-black-300 transition-colors"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    </DashboardLayout>
  )
}