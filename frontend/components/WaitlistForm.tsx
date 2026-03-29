'use client'

import { useState, useEffect } from 'react'
import type { FormEvent } from 'react'
import { analytics } from '@/lib/analytics'

import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Checkbox } from '@/components/ui/checkbox'
import { Textarea } from '@/components/ui/textarea'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

type WaitlistPersona = 'quant_dev' | 'trader' | 'engineer' | 'startup_founder' | 'other'

interface FormData {
  email: string
  persona: WaitlistPersona | ''
  persona_other: string // Custom persona when "other" is selected
  use_case: string
  consent: boolean
  company: string // Honeypot field
}

interface UTMParams {
  utm_source?: string
  utm_medium?: string
  utm_campaign?: string
}

interface WaitlistFormProps {
  onSuccess?: () => void
}

export default function WaitlistForm({ onSuccess }: WaitlistFormProps = {}) {
  const [formData, setFormData] = useState<FormData>({
    email: '',
    persona: '',
    persona_other: '',
    use_case: '',
    consent: false,
    company: '', // Honeypot - should remain empty
  })
  
  const [utmParams, setUtmParams] = useState<UTMParams>({})
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitStatus, setSubmitStatus] = useState<'idle' | 'success' | 'error'>('idle')
  const [errorMessage, setErrorMessage] = useState('')
  const [lastSubmitTime, setLastSubmitTime] = useState(0)

  // Capture UTM parameters on mount
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const params = new URLSearchParams(window.location.search)
      setUtmParams({
        utm_source: params.get('utm_source') || undefined,
        utm_medium: params.get('utm_medium') || undefined,
        utm_campaign: params.get('utm_campaign') || undefined,
      })
    }
  }, [])

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    
    // Simple debounce - prevent rapid submissions
    const now = Date.now()
    if (now - lastSubmitTime < 2000) {
      return
    }
    setLastSubmitTime(now)

    // Client-side validation
    if (!formData.email || !formData.consent) {
      const error = 'Please provide your email and consent to communications.'
      setErrorMessage(error)
      setSubmitStatus('error')
      analytics.trackFormError('email_consent', error)
      return
    }

    // Validate required persona field
    if (!formData.persona) {
      const error = 'Please select your role.'
      setErrorMessage(error)
      setSubmitStatus('error')
      analytics.trackFormError('persona', error)
      return
    }

    // Validate custom persona if "other" is selected
    if (formData.persona === 'other' && !formData.persona_other.trim()) {
      const error = 'Please specify your role.'
      setErrorMessage(error)
      setSubmitStatus('error')
      analytics.trackFormError('persona_other', error)
      return
    }

    // Validate required use case
    if (!formData.use_case.trim()) {
      const error = 'Please describe how you plan to use Zorro.'
      setErrorMessage(error)
      setSubmitStatus('error')
      analytics.trackFormError('use_case', error)
      return
    }

    // Email format validation
    const emailRegex = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/
    if (!emailRegex.test(formData.email)) {
      const error = 'Please enter a valid email address.'
      setErrorMessage(error)
      setSubmitStatus('error')
      analytics.trackFormError('email_format', error)
      return
    }

    setIsSubmitting(true)
    setSubmitStatus('idle')
    setErrorMessage('')

    try {
      const response = await fetch('/api/waitlist', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: formData.email,
          persona: formData.persona === 'other' ? formData.persona_other.trim() : formData.persona,
          use_case: formData.use_case.trim(),
          consent: formData.consent,
          company: formData.company, // Honeypot field
          ...utmParams,
        }),
      })

      const data = await response.json()

      if (data.ok) {
        setSubmitStatus('success')
        
        // Track successful submission
        analytics.trackWaitlistSubmission(
          formData.persona === 'other' ? formData.persona_other : formData.persona,
          formData.use_case,
          utmParams.utm_source
        )
        
        // Reset form
        setFormData({
          email: '',
          persona: '',
          persona_other: '',
          use_case: '',
          consent: false,
          company: '',
        })
        
        // Call onSuccess callback if provided
        if (onSuccess) {
          onSuccess()
        }
        
      } else {
        setSubmitStatus('error')
        setErrorMessage(data.message || 'Something went wrong. Please try again.')
      }
    } catch (error: unknown) {
      console.error('Submission error:', error)
      setSubmitStatus('error')
      setErrorMessage('Unable to connect. Please check your connection and try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  const personaOptions: { value: WaitlistPersona; label: string }[] = [
    { value: 'quant_dev', label: 'Quant Developer' },
    { value: 'trader', label: 'Algo Trader' },
    { value: 'engineer', label: 'Software Engineer' },
    { value: 'startup_founder', label: 'Startup Founder' },
    { value: 'other', label: 'Other' },
  ]

  return (
    <form onSubmit={handleSubmit} className="mt-1 space-y-4">
      {/* Email field */}
      <div>
        <Label htmlFor="email" className="text-zinc-700 dark:text-zinc-300">
          Email <span className="text-red-500">*</span>
        </Label>
        <Input
          type="email"
          id="email"
          name="email"
          required
          placeholder="you@company.com"
          value={formData.email}
          onChange={(e) => setFormData({ ...formData, email: e.target.value })}
          disabled={isSubmitting}
          className="mt-1 w-full rounded-xl border-zinc-300 dark:border-zinc-700 px-4 py-3 text-sm focus:border-[var(--zorro-green)] focus:ring-[var(--zorro-green)] dark:bg-zinc-900 dark:text-zinc-100"
          aria-label="Email address"
        />
      </div>

      {/* Persona dropdown */}
      <div>
        <Label htmlFor="persona" className="text-zinc-700 dark:text-zinc-300">
          I am a... <span className="text-red-500">*</span>
        </Label>
        <Select
          value={formData.persona}
          onValueChange={(value: WaitlistPersona) => setFormData({ ...formData, persona: value })}
          disabled={isSubmitting}
        >
          <SelectTrigger 
            id="persona"
            className="mt-1 w-full rounded-xl border-zinc-300 dark:border-zinc-700 bg-white dark:bg-zinc-900 text-zinc-900 dark:text-zinc-100"
            aria-label="Select your role"
          >
            <SelectValue placeholder="Select your role" />
          </SelectTrigger>
          <SelectContent className="bg-white dark:bg-zinc-900 border-zinc-300 dark:border-zinc-700">
            {personaOptions.map(option => (
              <SelectItem 
                key={option.value} 
                value={option.value}
                className="text-zinc-900 dark:text-zinc-100 focus:bg-zinc-100 dark:focus:bg-zinc-800"
              >
                {option.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {/* Custom persona input for "other" */}
      {formData.persona === 'other' && (
        <div>
          <Label htmlFor="persona_other" className="text-zinc-700 dark:text-zinc-300">
            Please specify your role <span className="text-red-500">*</span>
          </Label>
          <Input
            type="text"
            id="persona_other"
            name="persona_other"
            required
            placeholder="e.g., Portfolio Manager, Data Scientist..."
            value={formData.persona_other}
            onChange={(e) => setFormData({ ...formData, persona_other: e.target.value })}
            disabled={isSubmitting}
            maxLength={100}
            className="mt-1 w-full rounded-xl border-zinc-300 dark:border-zinc-700 px-4 py-3 text-sm focus:border-[var(--zorro-green)] focus:ring-[var(--zorro-green)] dark:bg-zinc-900 dark:text-zinc-100"
            aria-label="Specify your role"
          />
        </div>
      )}

      {/* Use case field */}
      <div>
        <Label htmlFor="use_case" className="text-zinc-700 dark:text-zinc-300">
          How do you plan to use Zorro? <span className="text-red-500">*</span>
        </Label>
        <Textarea
          id="use_case"
          name="use_case"
          placeholder="e.g., Build trading / investment strategies, automate research workflows..."
          value={formData.use_case}
          onChange={(e) => setFormData({ ...formData, use_case: e.target.value })}
          disabled={isSubmitting}
          maxLength={1000}
          rows={3}
          className="mt-1 w-full rounded-xl border-zinc-300 dark:border-zinc-700 bg-white dark:bg-zinc-900 text-zinc-900 dark:text-zinc-100 resize-none"
          aria-label="Describe your use case"
        />
        <p className="mt-1 text-xs text-zinc-500 dark:text-zinc-500">
          {formData.use_case.length}/1000 characters
        </p>
      </div>

      {/* Honeypot field - hidden from users */}
      <div className="hidden" aria-hidden="true">
        <Label htmlFor="company">Company</Label>
        <Input
          type="text"
          id="company"
          name="company"
          value={formData.company}
          onChange={(e) => setFormData({ ...formData, company: e.target.value })}
          tabIndex={-1}
          autoComplete="off"
        />
      </div>

      {/* Consent checkbox */}
      <div className="flex items-start gap-2">
        <Checkbox
          id="consent"
          checked={formData.consent}
          onCheckedChange={(checked) => setFormData({ ...formData, consent: checked as boolean })}
          disabled={isSubmitting}
          className="mt-1 border-zinc-300 dark:border-zinc-700 data-[state=checked]:bg-[var(--zorro-green)] data-[state=checked]:border-[var(--zorro-green)]"
          aria-label="Consent to receive communications"
        />
        <Label 
          htmlFor="consent" 
          className="text-sm text-zinc-600 dark:text-zinc-400 cursor-pointer"
        >
          I agree to receive updates about Zorro and understand I can unsubscribe anytime. <span className="text-red-500">*</span>
        </Label>
      </div>

      {/* Submit button */}
      <Button 
        type="submit"
        disabled={isSubmitting || !formData.email || !formData.consent || !formData.persona || !formData.use_case || (formData.persona === 'other' && !formData.persona_other)}
        className="w-full bg-[#00C805] hover:bg-[#00B004] text-black font-semibold rounded-xl px-6 py-3 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        aria-label="Join the waitlist"
      >
        {isSubmitting ? 'Joining...' : 'Join Waitlist'}
      </Button>

      {/* Status messages */}
      {submitStatus === 'success' && (
        <div className="p-3 rounded-lg bg-green-50 dark:bg-green-950 border border-green-200 dark:border-green-800">
          <p className="text-sm text-green-800 dark:text-green-200 font-medium">
            🎉 Welcome to the waitlist! Check your email for confirmation.
          </p>
        </div>
      )}

      {submitStatus === 'error' && (
        <div className="p-3 rounded-lg bg-red-50 dark:bg-red-950 border border-red-200 dark:border-red-800">
          <p className="text-sm text-red-800 dark:text-red-200">
            {errorMessage}
          </p>
        </div>
      )}

      {/* Privacy notice */}
      <p className="text-xs text-zinc-500 dark:text-zinc-400 text-center">
        We respect your privacy and will never share your information.
      </p>
    </form>
  )
}