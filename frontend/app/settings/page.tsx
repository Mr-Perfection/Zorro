'use client'

import { useState } from 'react'
import DashboardLayout from '@/components/layout/DashboardLayout'
import { Search, Check, AlertCircle, ChevronLeft, ChevronRight } from 'lucide-react'

export default function SettingsPage() {
  const [currentStock] = useState({
    symbol: 'NVDA',
    name: 'NVIDIA Corporation',
  })
  const [emailEnabled, setEmailEnabled] = useState(true)
  const [isChangingStock, setIsChangingStock] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [isSaving, setIsSaving] = useState(false)
  const [saveMessage, setSaveMessage] = useState('')

  // Mock extended history for pagination demo
  const stockHistory = [
    { symbol: 'AAPL', name: 'Apple Inc.', period: 'Nov 15 - Dec 1' },
    { symbol: 'TSLA', name: 'Tesla, Inc.', period: 'Oct 20 - Nov 14' },
    { symbol: 'GOOGL', name: 'Alphabet Inc.', period: 'Sep 10 - Oct 19' },
    { symbol: 'MSFT', name: 'Microsoft Corporation', period: 'Aug 5 - Sep 9' },
    { symbol: 'AMZN', name: 'Amazon.com, Inc.', period: 'Jul 1 - Aug 4' },
    { symbol: 'META', name: 'Meta Platforms', period: 'Jun 1 - Jun 30' },
    { symbol: 'NFLX', name: 'Netflix, Inc.', period: 'May 1 - May 31' },
  ]

  const HISTORY_ITEMS_PER_PAGE = 3
  const [historyPage, setHistoryPage] = useState(1)
  const totalHistoryPages = Math.ceil(stockHistory.length / HISTORY_ITEMS_PER_PAGE)
  const paginatedHistory = stockHistory.slice(
    (historyPage - 1) * HISTORY_ITEMS_PER_PAGE,
    historyPage * HISTORY_ITEMS_PER_PAGE
  )

  const handleSaveSettings = async () => {
    setIsSaving(true)
    // Simulate API call
    setTimeout(() => {
      setIsSaving(false)
      setSaveMessage('Settings saved successfully!')
      setTimeout(() => setSaveMessage(''), 3000)
    }, 1000)
  }

  return (
    <DashboardLayout>
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="heading-2">Settings</h1>
          <p className="text-zorro-gray-400 mt-2">
            Manage your preferences and account settings
          </p>
        </div>

        {/* Save Message */}
        {saveMessage && (
          <div className="mb-6 p-4 bg-zorro-green/10 border border-zorro-green/20 rounded-lg flex items-center gap-2">
            <Check className="w-5 h-5 text-zorro-green" />
            <span className="text-zorro-green">{saveMessage}</span>
          </div>
        )}

        <div className="space-y-6">
          {/* Stock Management */}
          <div className="card-base p-6">
            <h2 className="heading-4 mb-4">Stock Management</h2>
            
            <div className="mb-6">
              <label className="block text-sm font-medium text-zorro-gray-300 mb-2">
                Currently Following
              </label>
              <div className="bg-zorro-black-500 p-4 rounded-lg flex items-center justify-between">
                <div>
                  <p className="font-semibold text-white">{currentStock.symbol}</p>
                  <p className="text-sm text-zorro-gray-400">{currentStock.name}</p>
                </div>
                <button
                  onClick={() => setIsChangingStock(!isChangingStock)}
                  className="btn-base btn-secondary px-4 py-2 text-sm"
                >
                  Change Stock
                </button>
              </div>
            </div>

            {isChangingStock && (
              <div className="mb-6 p-4 bg-zorro-black-500 rounded-lg">
                <div className="relative mb-4">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-zorro-gray-500" />
                  <input
                    type="text"
                    placeholder="Search for a stock..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="input-base pl-10"
                  />
                </div>
                <p className="text-sm text-zorro-gray-400">
                  Type a ticker symbol or company name to search
                </p>
              </div>
            )}

            <div>
              <h3 className="text-sm font-medium text-zorro-gray-300 mb-3">History</h3>
              <div className="space-y-2">
                {paginatedHistory.map((stock) => (
                  <div
                    key={stock.symbol}
                    className="flex items-center justify-between py-2 text-sm"
                  >
                    <div>
                      <span className="text-white font-medium">{stock.symbol}</span>
                      <span className="text-zorro-gray-500 mx-2">•</span>
                      <span className="text-zorro-gray-400">{stock.name}</span>
                    </div>
                    <span className="text-zorro-gray-500">{stock.period}</span>
                  </div>
                ))}
              </div>
              
              {/* Pagination for History */}
              {totalHistoryPages > 1 && (
                <div className="flex items-center justify-center gap-2 mt-4">
                  <button
                    onClick={() => setHistoryPage(historyPage - 1)}
                    disabled={historyPage === 1}
                    className="p-1 rounded bg-zorro-black-500 border border-zorro-gray-700 disabled:opacity-50 disabled:cursor-not-allowed hover:bg-zorro-black-400 transition-colors"
                  >
                    <ChevronLeft className="w-3 h-3" />
                  </button>
                  
                  <span className="text-xs text-zorro-gray-400">
                    {historyPage} / {totalHistoryPages}
                  </span>
                  
                  <button
                    onClick={() => setHistoryPage(historyPage + 1)}
                    disabled={historyPage === totalHistoryPages}
                    className="p-1 rounded bg-zorro-black-500 border border-zorro-gray-700 disabled:opacity-50 disabled:cursor-not-allowed hover:bg-zorro-black-400 transition-colors"
                  >
                    <ChevronRight className="w-3 h-3" />
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Email Settings */}
          <div className="card-base p-6">
            <h2 className="heading-4 mb-4">Email Settings</h2>
            
            <div className="bg-zorro-yellow/10 border border-zorro-yellow/20 rounded-lg p-4 mb-6 flex items-start gap-3">
              <AlertCircle className="w-5 h-5 text-zorro-yellow mt-0.5" />
              <div className="text-sm text-zorro-yellow">
                <p className="font-semibold mb-1">MVP Settings</p>
                <p>These settings are fixed for the MVP version:</p>
                <ul className="mt-2 space-y-1">
                  <li>• Delivery Time: 8:00 AM EST</li>
                  <li>• Complexity: Intermediate</li>
                  <li>• Frequency: Weekdays Only</li>
                </ul>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-white">Email Delivery</p>
                <p className="text-sm text-zorro-gray-400 mt-1">
                  Receive daily AI analysis reports via email
                </p>
              </div>
              <button
                onClick={() => setEmailEnabled(!emailEnabled)}
                className={`
                  relative inline-flex h-6 w-11 items-center rounded-full transition-colors
                  ${emailEnabled ? 'bg-zorro-green' : 'bg-zorro-gray-700'}
                `}
              >
                <span
                  className={`
                    inline-block h-4 w-4 transform rounded-full bg-white transition-transform
                    ${emailEnabled ? 'translate-x-6' : 'translate-x-1'}
                  `}
                />
              </button>
            </div>
          </div>

          {/* Account Settings */}
          <div className="card-base p-6">
            <h2 className="heading-4 mb-4">Account Settings</h2>
            
            <div className="space-y-4">
              <div>
                <p className="text-sm text-zorro-gray-400">Email</p>
                <p className="text-white">user@example.com</p>
              </div>
              <div>
                <p className="text-sm text-zorro-gray-400">Provider</p>
                <p className="text-white">Google</p>
              </div>
              <div>
                <p className="text-sm text-zorro-gray-400">Member Since</p>
                <p className="text-white">December 1, 2024</p>
              </div>
            </div>

            <div className="mt-6 pt-6 border-t border-zorro-gray-800">
              <button className="text-zorro-red hover:text-zorro-red-400 transition-colors text-sm font-medium">
                Delete Account
              </button>
            </div>
          </div>

          {/* Save Button */}
          <div className="flex justify-end">
            <button
              onClick={handleSaveSettings}
              disabled={isSaving}
              className="btn-base btn-primary px-6 py-2.5 disabled:opacity-50"
            >
              {isSaving ? 'Saving...' : 'Save Settings'}
            </button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  )
}