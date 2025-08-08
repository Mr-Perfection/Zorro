'use client'

import { useState, useEffect } from 'react'
import { Search, TrendingUp, TrendingDown } from 'lucide-react'

interface Stock {
  symbol: string
  name: string
  price: number
  change: number
  changePercent: number
}

interface StockSelectionProps {
  onSelect: (stock: Stock) => void
}

// Mock data - will be replaced with real API
const popularStocks: Stock[] = [
  { symbol: 'NVDA', name: 'NVIDIA Corporation', price: 482.37, change: 12.45, changePercent: 2.65 },
  { symbol: 'AAPL', name: 'Apple Inc.', price: 195.89, change: 2.34, changePercent: 1.21 },
  { symbol: 'TSLA', name: 'Tesla, Inc.', price: 238.45, change: -1.92, changePercent: -0.80 },
  { symbol: 'AMZN', name: 'Amazon.com, Inc.', price: 178.23, change: 1.56, changePercent: 0.88 },
  { symbol: 'GOOGL', name: 'Alphabet Inc.', price: 142.57, change: 2.51, changePercent: 1.79 },
  { symbol: 'MSFT', name: 'Microsoft Corporation', price: 378.91, change: 1.14, changePercent: 0.30 },
]

export default function StockSelection({ onSelect }: StockSelectionProps) {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedStock, setSelectedStock] = useState<Stock | null>(null)
  const [searchResults, setSearchResults] = useState<Stock[]>([])
  const [isSearching, setIsSearching] = useState(false)

  useEffect(() => {
    if (searchQuery.length > 0) {
      setIsSearching(true)
      // Simulate API search
      const timer = setTimeout(() => {
        const filtered = popularStocks.filter(
          (stock) =>
            stock.symbol.toLowerCase().includes(searchQuery.toLowerCase()) ||
            stock.name.toLowerCase().includes(searchQuery.toLowerCase())
        )
        setSearchResults(filtered)
        setIsSearching(false)
      }, 300)
      return () => clearTimeout(timer)
    } else {
      setSearchResults([])
    }
  }, [searchQuery])

  const handleStockSelect = (stock: Stock) => {
    setSelectedStock(stock)
  }

  const handleContinue = () => {
    if (selectedStock) {
      onSelect(selectedStock)
    }
  }

  const displayStocks = searchQuery ? searchResults : popularStocks

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <div className="text-center mb-8">
        <h2 className="heading-2 mb-3">Which stock would you like to follow?</h2>
        <p className="text-zorro-gray-400">
          Start with one stock. You can add more later.
        </p>
      </div>

      <div className="relative mb-6">
        <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-zorro-gray-500" />
        <input
          type="text"
          placeholder="Search ticker or company name..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="input-base pl-12"
        />
      </div>

      {!searchQuery && (
        <p className="text-sm text-zorro-gray-500 mb-4">Popular Choices</p>
      )}

      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 mb-6">
        {displayStocks.map((stock) => {
          const isPositive = stock.change >= 0
          const isSelected = selectedStock?.symbol === stock.symbol
          
          return (
            <button
              key={stock.symbol}
              onClick={() => handleStockSelect(stock)}
              className={`
                card-base p-4 text-left transition-all duration-200
                hover:border-zorro-gray-600
                ${isSelected 
                  ? 'border-zorro-green bg-zorro-green/10' 
                  : ''
                }
              `}
            >
              <div className="flex items-start justify-between mb-2">
                <span className="font-bold text-white">{stock.symbol}</span>
                {isPositive ? (
                  <TrendingUp className="w-4 h-4 text-zorro-green" />
                ) : (
                  <TrendingDown className="w-4 h-4 text-zorro-red" />
                )}
              </div>
              <p className={isPositive ? 'text-zorro-green text-sm' : 'text-zorro-red text-sm'}>
                {isPositive ? '+' : ''}{stock.changePercent.toFixed(1)}%
              </p>
            </button>
          )
        })}
      </div>

      {searchQuery && searchResults.length === 0 && !isSearching && (
        <div className="text-center py-8 text-zorro-gray-500">
          No stocks found matching &quot;{searchQuery}&quot;
        </div>
      )}

      {selectedStock && (
        <div className="bg-zorro-green/10 border border-zorro-green rounded-xl p-4 mb-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-zorro-green mb-1">Selected Stock</p>
              <p className="font-bold text-white">
                {selectedStock.symbol} - {selectedStock.name}
              </p>
            </div>
            <button
              onClick={() => setSelectedStock(null)}
              className="text-zorro-gray-400 hover:text-white transition-colors"
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>
      )}

      <button
        onClick={handleContinue}
        disabled={!selectedStock}
        className={`
          w-full btn-base py-3 px-6 text-base
          ${selectedStock 
            ? 'btn-primary' 
            : 'bg-zorro-black-400 text-zorro-gray-500 cursor-not-allowed border border-zorro-gray-700'
          }
        `}
      >
        Continue
      </button>
    </div>
  )
}