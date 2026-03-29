'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

export default function SignupForm() {
  const [email, setEmail] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    // TODO: Handle email submission
    console.log('Email submitted:', email)
    setEmail('')
    alert('Thank you for joining the waitlist!')
  }

  return (
    <form onSubmit={handleSubmit} className="mt-6 grid grid-cols-1 sm:grid-cols-[1fr_auto] gap-3">
      <Input
        type="email"
        name="email"
        required
        placeholder="you@company.com"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        className="w-full rounded-xl border-zinc-300 dark:border-zinc-700 px-4 py-3 text-sm focus:border-[var(--zorro-green)] focus:ring-[var(--zorro-green)] dark:bg-zinc-900 dark:text-zinc-100"
      />
      <Button 
        type="submit"
        className="bg-[var(--zorro-green)] hover:opacity-90 text-black font-semibold rounded-xl px-6 py-3"
      >
        Join Waitlist
      </Button>
    </form>
  )
}