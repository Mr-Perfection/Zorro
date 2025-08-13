import { NextRequest, NextResponse } from 'next/server'
import { createClient } from '@supabase/supabase-js'

// Type definitions
type WaitlistPersona = 'quant_dev' | 'trader' | 'engineer' | 'startup_founder' | 'other'

interface WaitlistSubmission {
  email: string
  consent: boolean
  persona?: WaitlistPersona | string // Can be enum value or custom string
  use_case?: string
  utm_source?: string
  utm_medium?: string
  utm_campaign?: string
  company?: string // Honeypot field
}

interface ErrorResponse {
  ok: false
  error: 'EMAIL_AND_CONSENT_REQUIRED' | 'DUPLICATE' | 'INSERT_FAILED' | 'SPAM_DETECTED' | 'INVALID_REQUEST'
  message: string
}

interface SuccessResponse {
  ok: true
  message: string
}

// Simple in-memory rate limiting (upgrade to Upstash/Vercel KV for production)
const rateLimitMap = new Map<string, number[]>()
const RATE_LIMIT_WINDOW = 60000 // 1 minute
const RATE_LIMIT_MAX_REQUESTS = 5

function checkRateLimit(identifier: string): boolean {
  const now = Date.now()
  const requests = rateLimitMap.get(identifier) || []
  
  // Filter out old requests
  const recentRequests = requests.filter(time => now - time < RATE_LIMIT_WINDOW)
  
  if (recentRequests.length >= RATE_LIMIT_MAX_REQUESTS) {
    return false
  }
  
  // Add current request
  recentRequests.push(now)
  rateLimitMap.set(identifier, recentRequests)
  
  // Clean up old entries periodically
  if (Math.random() < 0.01) {
    for (const [key, times] of rateLimitMap.entries()) {
      const recent = times.filter(time => now - time < RATE_LIMIT_WINDOW)
      if (recent.length === 0) {
        rateLimitMap.delete(key)
      } else {
        rateLimitMap.set(key, recent)
      }
    }
  }
  
  return true
}

export async function POST(request: NextRequest): Promise<NextResponse<SuccessResponse | ErrorResponse>> {
  try {
    // Parse request body
    let body: WaitlistSubmission
    try {
      body = await request.json()
    } catch {
      return NextResponse.json(
        { ok: false, error: 'INVALID_REQUEST', message: 'Invalid request format' } as ErrorResponse,
        { status: 400 }
      )
    }

    // Check honeypot field (spam detection)
    if (body.company) {
      console.log('[Waitlist] Honeypot triggered:', body.email)
      return NextResponse.json(
        { ok: false, error: 'SPAM_DETECTED', message: 'Request blocked' } as ErrorResponse,
        { status: 400 }
      )
    }

    // Validate required fields
    if (!body.email || !body.consent) {
      return NextResponse.json(
        { ok: false, error: 'EMAIL_AND_CONSENT_REQUIRED', message: 'Email and consent are required' } as ErrorResponse,
        { status: 400 }
      )
    }

    // Basic email validation
    const emailRegex = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/
    if (!emailRegex.test(body.email)) {
      return NextResponse.json(
        { ok: false, error: 'INVALID_REQUEST', message: 'Invalid email format' } as ErrorResponse,
        { status: 400 }
      )
    }

    // Rate limiting by IP
    const ip = request.headers.get('x-forwarded-for') || request.headers.get('x-real-ip') || 'unknown'
    if (!checkRateLimit(ip)) {
      return NextResponse.json(
        { ok: false, error: 'SPAM_DETECTED', message: 'Too many requests. Please try again later.' } as ErrorResponse,
        { status: 429 }
      )
    }

    // Validate persona - now required and can be custom string
    if (!body.persona) {
      return NextResponse.json(
        { ok: false, error: 'INVALID_REQUEST', message: 'Persona is required' } as ErrorResponse,
        { status: 400 }
      )
    }

    // Validate use_case - now required
    if (!body.use_case || body.use_case.trim().length === 0) {
      return NextResponse.json(
        { ok: false, error: 'INVALID_REQUEST', message: 'Use case is required' } as ErrorResponse,
        { status: 400 }
      )
    }

    // For custom personas (when original selection was "other"), store as text
    // For standard personas, validate against enum
    const validPersonas: WaitlistPersona[] = ['quant_dev', 'trader', 'engineer', 'startup_founder', 'other']
    let personaToStore: string | null = null
    
    if (validPersonas.includes(body.persona as WaitlistPersona)) {
      // It's a valid enum value, but if it's "other" we shouldn't store it
      // (the frontend should have sent the custom text instead)
      if (body.persona === 'other') {
        return NextResponse.json(
          { ok: false, error: 'INVALID_REQUEST', message: 'Custom persona text required' } as ErrorResponse,
          { status: 400 }
        )
      }
      personaToStore = body.persona
    } else {
      // It's a custom persona string - validate length
      if (body.persona.length > 100) {
        return NextResponse.json(
          { ok: false, error: 'INVALID_REQUEST', message: 'Persona description too long' } as ErrorResponse,
          { status: 400 }
        )
      }
      // Store custom persona as "other" in enum field, and the text separately if needed
      // For simplicity, we'll store the custom text in the persona field as text
      personaToStore = 'other' // Store as 'other' in the enum
    }

    // Validate use_case length
    if (body.use_case && body.use_case.length > 1000) {
      return NextResponse.json(
        { ok: false, error: 'INVALID_REQUEST', message: 'Use case description too long' } as ErrorResponse,
        { status: 400 }
      )
    }

    // Initialize Supabase client with service role key
    const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL
    const supabaseServiceKey = process.env.SUPABASE_SERVICE_ROLE_KEY

    if (!supabaseUrl || !supabaseServiceKey) {
      console.error('[Waitlist] Missing Supabase configuration')
      return NextResponse.json(
        { ok: false, error: 'INSERT_FAILED', message: 'Configuration error' } as ErrorResponse,
        { status: 500 }
      )
    }

    const supabase = createClient(supabaseUrl, supabaseServiceKey, {
      auth: {
        autoRefreshToken: false,
        persistSession: false
      }
    })

    // Prepare data for insertion
    const insertData = {
      email: body.email.toLowerCase().trim(),
      consent: body.consent,
      persona: personaToStore, // Will be enum value or 'other' for custom personas
      use_case: body.use_case.trim(),
      utm_source: body.utm_source || null,
      utm_medium: body.utm_medium || null,
      utm_campaign: body.utm_campaign || null
    }

    // Insert into database
    const { error } = await supabase
      .from('waitlist_submissions')
      .insert([insertData])

    if (error) {
      // Check for duplicate email
      if (error.code === '23505') { // Unique constraint violation
        console.log('[Waitlist] Duplicate email attempt:', body.email)
        // Return success to avoid leaking information
        return NextResponse.json(
          { ok: true, message: 'Thank you for your interest! You\'re on the list.' } as SuccessResponse,
          { status: 200 }
        )
      }

      // Log detailed error server-side only
      console.error('[Waitlist] Database error:', error)
      
      return NextResponse.json(
        { ok: false, error: 'INSERT_FAILED', message: 'Unable to process your request. Please try again.' } as ErrorResponse,
        { status: 500 }
      )
    }

    // Success
    console.log('[Waitlist] New submission:', body.email)
    
    // Optional: Add analytics event tracking here
    // if (typeof window !== 'undefined' && window.plausible) {
    //   window.plausible('waitlist_submitted', { props: { persona: body.persona } })
    // }

    return NextResponse.json(
      { ok: true, message: 'Welcome to the waitlist! We\'ll be in touch soon.' } as SuccessResponse,
      { status: 200 }
    )

  } catch (error) {
    console.error('[Waitlist] Unexpected error:', error)
    return NextResponse.json(
      { ok: false, error: 'INSERT_FAILED', message: 'An unexpected error occurred' } as ErrorResponse,
      { status: 500 }
    )
  }
}

// Export runtime config for Edge Runtime (optional, can use Node.js runtime if preferred)
export const runtime = 'edge'