'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import PersonaSelection from '@/components/onboarding/PersonaSelection'
import StockSelection from '@/components/onboarding/StockSelection'
import DiscordInvite from '@/components/onboarding/DiscordInvite'

interface Stock {
  symbol: string
  name: string
  price: number
  change: number
  changePercent: number
}

type OnboardingStep = 'persona' | 'stock' | 'discord'

export default function OnboardingPage() {
  const [currentStep, setCurrentStep] = useState<OnboardingStep>('persona')
  const [onboardingData, setOnboardingData] = useState<{
    persona: string
    stock: Stock | null
    discordJoined: boolean
  }>({
    persona: '',
    stock: null,
    discordJoined: false,
  })
  const router = useRouter()

  const handlePersonaSelect = (personaId: string) => {
    setOnboardingData({ ...onboardingData, persona: personaId })
    setCurrentStep('stock')
  }

  const handleStockSelect = (stock: Stock) => {
    setOnboardingData({ ...onboardingData, stock })
    setCurrentStep('discord')
  }

  const handleDiscordJoin = () => {
    setOnboardingData({ ...onboardingData, discordJoined: true })
    completeOnboarding()
  }

  const handleDiscordSkip = () => {
    completeOnboarding()
  }

  const completeOnboarding = async () => {
    // TODO: Save onboarding data to Supabase
    console.log('Onboarding complete:', onboardingData)
    router.push('/dashboard')
  }

  const getProgressPercentage = () => {
    switch (currentStep) {
      case 'persona':
        return 33
      case 'stock':
        return 66
      case 'discord':
        return 100
      default:
        return 0
    }
  }

  const getStepNumber = () => {
    switch (currentStep) {
      case 'persona':
        return 1
      case 'stock':
        return 2
      case 'discord':
        return 3
      default:
        return 1
    }
  }

  return (
    <div className="min-h-screen bg-zorro-black">
      {/* Header */}
      <div className="bg-zorro-black border-b border-zorro-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <h1 className="text-xl font-bold text-white">Zorro Daily</h1>
            <span className="text-sm text-zorro-gray-400">
              Step {getStepNumber()} of 3
            </span>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="w-full bg-zorro-black-400">
        <div
          className="h-1 bg-zorro-green transition-all duration-500"
          style={{ width: `${getProgressPercentage()}%` }}
        />
      </div>

      {/* Content */}
      <div className="flex-1">
        {currentStep === 'persona' && (
          <PersonaSelection onSelect={handlePersonaSelect} />
        )}
        {currentStep === 'stock' && (
          <StockSelection onSelect={handleStockSelect} />
        )}
        {currentStep === 'discord' && (
          <DiscordInvite onJoin={handleDiscordJoin} onSkip={handleDiscordSkip} />
        )}
      </div>
    </div>
  )
}