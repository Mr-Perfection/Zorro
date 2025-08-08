'use client'

import { useState } from 'react'
import { Target, TrendingUp, Activity, Briefcase } from 'lucide-react'

interface PersonaOption {
  id: string
  icon: React.ReactNode
  title: string
  description: string
}

interface PersonaSelectionProps {
  onSelect: (personaId: string) => void
}

const personas: PersonaOption[] = [
  {
    id: 'beginner',
    icon: <Target className="w-6 h-6" />,
    title: 'New to investing',
    description: 'I want to learn the basics and start building wealth',
  },
  {
    id: 'casual',
    icon: <TrendingUp className="w-6 h-6" />,
    title: 'Casual investor',
    description: 'Growing my savings safely with occasional trades',
  },
  {
    id: 'active',
    icon: <Activity className="w-6 h-6" />,
    title: 'Active trader',
    description: 'Seeking better tools and insights for frequent trading',
  },
  {
    id: 'busy',
    icon: <Briefcase className="w-6 h-6" />,
    title: 'Building wealth',
    description: 'No time for research but want smart investments',
  },
]

export default function PersonaSelection({ onSelect }: PersonaSelectionProps) {
  const [selectedPersona, setSelectedPersona] = useState<string | null>(null)

  const handleSelect = (personaId: string) => {
    setSelectedPersona(personaId)
    setTimeout(() => onSelect(personaId), 300) // Small delay for visual feedback
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <div className="text-center mb-8">
        <h2 className="heading-2 mb-3">Which best describes you?</h2>
        <p className="text-zorro-gray-400">
          We&apos;ll personalize your experience based on your investing style
        </p>
      </div>

      <div className="grid gap-4">
        {personas.map((persona) => (
          <button
            key={persona.id}
            onClick={() => handleSelect(persona.id)}
            className={`
              card-base p-6 text-left transition-all duration-200
              hover:border-zorro-green hover:shadow-lg
              ${selectedPersona === persona.id 
                ? 'border-zorro-green bg-zorro-green/5 shadow-lg' 
                : 'hover:bg-zorro-black-300'
              }
            `}
          >
            <div className="flex items-start gap-4">
              <div className={`
                p-3 rounded-lg
                ${selectedPersona === persona.id 
                  ? 'bg-zorro-green/20 text-zorro-green' 
                  : 'bg-zorro-black-500 text-zorro-gray-400'
                }
              `}>
                {persona.icon}
              </div>
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-white mb-1">
                  {persona.title}
                </h3>
                <p className="text-zorro-gray-400">
                  {persona.description}
                </p>
              </div>
              {selectedPersona === persona.id && (
                <div className="flex items-center justify-center w-6 h-6 rounded-full bg-zorro-green mt-1">
                  <svg className="w-4 h-4 text-black" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                  </svg>
                </div>
              )}
            </div>
          </button>
        ))}
      </div>
    </div>
  )
}