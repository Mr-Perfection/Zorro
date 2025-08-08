'use client'

import { TrendingUp, TrendingDown, Info, ChevronRight } from 'lucide-react'

interface StockCardProps {
  symbol: string
  companyName: string
  currentPrice: number
  priceChange: number
  priceChangePercent: number
  aiSentiment: 'BUY' | 'SELL' | 'HOLD'
  confidenceScore: number
  keyFactors: string[]
  volume?: string
  marketCap?: string
  peRatio?: number
  onViewReport?: () => void
  isCompact?: boolean
}

export default function StockCard({
  symbol,
  companyName,
  currentPrice,
  priceChange,
  priceChangePercent,
  aiSentiment,
  confidenceScore,
  keyFactors,
  volume,
  marketCap,
  peRatio,
  onViewReport,
  isCompact = false,
}: StockCardProps) {
  const isPositive = priceChange >= 0
  const sentimentColor = {
    BUY: 'text-zorro-green border-zorro-green bg-zorro-green/10',
    SELL: 'text-zorro-red border-zorro-red bg-zorro-red/10',
    HOLD: 'text-zorro-yellow border-zorro-yellow bg-zorro-yellow/10',
  }[aiSentiment]

  if (isCompact) {
    return (
      <div
        className="card-base card-hover p-4 cursor-pointer"
        onClick={onViewReport}
      >
        <div className="flex items-center justify-between">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-lg font-bold text-white">{symbol}</span>
              <span className={`text-sm px-2 py-0.5 rounded border ${sentimentColor}`}>
                {aiSentiment}
              </span>
            </div>
            <p className="text-sm text-zorro-gray-400 mt-1">{companyName}</p>
          </div>
          <div className="text-right">
            <p className="price-display text-lg">${currentPrice.toFixed(2)}</p>
            <p className={isPositive ? 'price-change-positive' : 'price-change-negative'}>
              {isPositive ? '+' : ''}{priceChange.toFixed(2)} ({isPositive ? '+' : ''}{priceChangePercent.toFixed(2)}%)
            </p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="card-base p-6">
      <div className="flex items-start justify-between mb-4">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <h3 className="heading-4">{symbol}</h3>
            {isPositive ? (
              <TrendingUp className="w-5 h-5 text-zorro-green" />
            ) : (
              <TrendingDown className="w-5 h-5 text-zorro-red" />
            )}
          </div>
          <p className="text-zorro-gray-400">{companyName}</p>
        </div>
        <div className={`px-3 py-1.5 rounded-lg border ${sentimentColor}`}>
          <span className="font-semibold">AI Sentiment: {aiSentiment}</span>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-6">
        <div>
          <p className="metric-label">Current Price</p>
          <p className="price-display">${currentPrice.toFixed(2)}</p>
        </div>
        <div>
          <p className="metric-label">Today&apos;s Change</p>
          <p className={isPositive ? 'price-change-positive' : 'price-change-negative'}>
            {isPositive ? '+' : ''}{priceChange.toFixed(2)} ({isPositive ? '+' : ''}{priceChangePercent.toFixed(2)}%)
            {isPositive ? ' ↑' : ' ↓'}
          </p>
        </div>
      </div>

      <div className="mb-6">
        <div className="flex items-center gap-2 mb-2">
          <p className="metric-label">Confidence Score</p>
          <div className="group relative">
            <Info className="w-3 h-3 text-zorro-gray-500 cursor-help" />
            <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2 py-1 bg-zorro-black-300 text-xs text-zorro-gray-300 rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none">
              AI Estimate across market factors
            </div>
          </div>
        </div>
        <div className="relative bg-zorro-black-500 rounded-full h-2 overflow-hidden">
          <div
            className="absolute top-0 left-0 h-full bg-gradient-to-r from-zorro-green to-zorro-green-600 transition-all duration-500"
            style={{ width: `${confidenceScore}%` }}
          />
        </div>
        <p className="text-sm text-zorro-gray-400 mt-1">{confidenceScore}%</p>
      </div>

      <div className="mb-6">
        <p className="metric-label mb-2">Key Factors</p>
        <ul className="space-y-1.5">
          {keyFactors.slice(0, 3).map((factor, index) => (
            <li key={index} className="flex items-start gap-2 text-sm text-zorro-gray-200">
              <span className="text-zorro-green mt-1">•</span>
              <span>{factor}</span>
            </li>
          ))}
        </ul>
      </div>

      {(volume || marketCap || peRatio) && (
        <div className="grid grid-cols-3 gap-4 mb-6 pt-4 border-t border-zorro-gray-800">
          {volume && (
            <div>
              <p className="metric-label">Volume</p>
              <p className="metric-value">{volume}</p>
            </div>
          )}
          {marketCap && (
            <div>
              <p className="metric-label">Mkt Cap</p>
              <p className="metric-value">{marketCap}</p>
            </div>
          )}
          {peRatio && (
            <div>
              <p className="metric-label">P/E</p>
              <p className="metric-value">{peRatio.toFixed(1)}</p>
            </div>
          )}
        </div>
      )}

      {onViewReport && (
        <button
          onClick={onViewReport}
          className="w-full btn-base btn-primary py-2.5 px-4 flex items-center justify-center gap-2 group"
        >
          View Full Report
          <ChevronRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
        </button>
      )}
    </div>
  )
}