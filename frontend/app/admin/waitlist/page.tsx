'use client'

import { useState, useEffect } from 'react'
import { createClient } from '@/lib/supabase/client'
import { Button } from '@/components/ui/button'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

interface WaitlistEntry {
  id: string
  email: string
  persona: string
  use_case: string
  consent: boolean
  utm_source: string | null
  utm_medium: string | null
  utm_campaign: string | null
  created_at: string
  confirmed_at: string | null
}

export default function WaitlistAdmin() {
  const [entries, setEntries] = useState<WaitlistEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filter, setFilter] = useState<string>('all')
  const [searchTerm, setSearchTerm] = useState('')
  const [sortBy, setSortBy] = useState<'newest' | 'oldest'>('newest')

  useEffect(() => {
    fetchWaitlistEntries()
  }, [])

  const fetchWaitlistEntries = async () => {
    try {
      setLoading(true)
      
      // Use the secure admin API route
      const response = await fetch('/api/admin/waitlist', {
        headers: {
          // In production, get this token from a secure auth system
          'Authorization': `Bearer ${process.env.NEXT_PUBLIC_ADMIN_TOKEN || 'your-secure-admin-token'}`
        }
      })

      if (!response.ok) {
        const errorData = await response.json()
        console.error('Error fetching waitlist:', errorData)
        setError(errorData.message || 'Unable to fetch waitlist entries.')
        return
      }

      const { data } = await response.json()
      setEntries(data || [])
    } catch (err) {
      console.error('Unexpected error:', err)
      setError('An unexpected error occurred')
    } finally {
      setLoading(false)
    }
  }

  const exportToCSV = () => {
    const headers = ['Email', 'Persona', 'Use Case', 'UTM Source', 'UTM Medium', 'UTM Campaign', 'Created At']
    const csvContent = [
      headers.join(','),
      ...filteredEntries.map(entry => [
        entry.email,
        entry.persona,
        `"${entry.use_case.replace(/"/g, '""')}"`,
        entry.utm_source || '',
        entry.utm_medium || '',
        entry.utm_campaign || '',
        new Date(entry.created_at).toLocaleString()
      ].join(','))
    ].join('\n')

    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `waitlist_${new Date().toISOString().split('T')[0]}.csv`
    a.click()
    window.URL.revokeObjectURL(url)
  }

  const filteredEntries = entries
    .filter(entry => {
      if (filter !== 'all' && entry.persona !== filter) return false
      if (searchTerm && !entry.email.toLowerCase().includes(searchTerm.toLowerCase())) return false
      return true
    })
    .sort((a, b) => {
      const dateA = new Date(a.created_at).getTime()
      const dateB = new Date(b.created_at).getTime()
      return sortBy === 'newest' ? dateB - dateA : dateA - dateB
    })

  const personaCounts = entries.reduce((acc, entry) => {
    acc[entry.persona] = (acc[entry.persona] || 0) + 1
    return acc
  }, {} as Record<string, number>)

  if (loading) {
    return (
      <div className="min-h-screen bg-white dark:bg-zinc-950 p-8">
        <div className="max-w-7xl mx-auto">
          <h1 className="text-3xl font-bold mb-8">Loading waitlist entries...</h1>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-white dark:bg-zinc-950 p-8">
        <div className="max-w-7xl mx-auto">
          <h1 className="text-3xl font-bold mb-4 text-red-600">Error</h1>
          <p className="text-zinc-600 dark:text-zinc-400">{error}</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-white dark:bg-zinc-950 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-3xl font-bold">Waitlist Dashboard</h1>
          <Button onClick={exportToCSV} className="bg-[var(--zorro-green)] hover:opacity-90 text-black">
            Export to CSV
          </Button>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="p-4 rounded-lg border border-zinc-200 dark:border-zinc-800">
            <h3 className="text-sm text-zinc-600 dark:text-zinc-400">Total Signups</h3>
            <p className="text-2xl font-bold">{entries.length}</p>
          </div>
          {Object.entries(personaCounts).map(([persona, count]) => (
            <div key={persona} className="p-4 rounded-lg border border-zinc-200 dark:border-zinc-800">
              <h3 className="text-sm text-zinc-600 dark:text-zinc-400">{persona}</h3>
              <p className="text-2xl font-bold">{count}</p>
            </div>
          ))}
        </div>

        {/* Filters */}
        <div className="flex gap-4 mb-6">
          <div className="flex-1">
            <Label htmlFor="search">Search by email</Label>
            <Input
              id="search"
              type="text"
              placeholder="Search email..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="mt-1"
            />
          </div>
          <div>
            <Label htmlFor="filter">Filter by persona</Label>
            <Select value={filter} onValueChange={setFilter}>
              <SelectTrigger id="filter" className="w-[180px] mt-1">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Personas</SelectItem>
                <SelectItem value="quant_dev">Quant Developer</SelectItem>
                <SelectItem value="trader">Algo Trader</SelectItem>
                <SelectItem value="engineer">Software Engineer</SelectItem>
                <SelectItem value="startup_founder">Startup Founder</SelectItem>
                <SelectItem value="other">Other</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div>
            <Label htmlFor="sort">Sort by</Label>
            <Select value={sortBy} onValueChange={(value: 'newest' | 'oldest') => setSortBy(value)}>
              <SelectTrigger id="sort" className="w-[150px] mt-1">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="newest">Newest First</SelectItem>
                <SelectItem value="oldest">Oldest First</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full border-collapse">
            <thead>
              <tr className="border-b border-zinc-200 dark:border-zinc-800">
                <th className="text-left p-2">Email</th>
                <th className="text-left p-2">Persona</th>
                <th className="text-left p-2">Use Case</th>
                <th className="text-left p-2">UTM Source</th>
                <th className="text-left p-2">Date</th>
              </tr>
            </thead>
            <tbody>
              {filteredEntries.map((entry) => (
                <tr key={entry.id} className="border-b border-zinc-100 dark:border-zinc-900">
                  <td className="p-2">{entry.email}</td>
                  <td className="p-2">
                    <span className="px-2 py-1 rounded-full text-xs bg-zinc-100 dark:bg-zinc-800">
                      {entry.persona}
                    </span>
                  </td>
                  <td className="p-2 max-w-xs truncate" title={entry.use_case}>
                    {entry.use_case}
                  </td>
                  <td className="p-2">{entry.utm_source || '-'}</td>
                  <td className="p-2 text-sm text-zinc-600 dark:text-zinc-400">
                    {new Date(entry.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {filteredEntries.length === 0 && (
          <div className="text-center py-8 text-zinc-500">
            No entries found
          </div>
        )}
      </div>
    </div>
  )
}