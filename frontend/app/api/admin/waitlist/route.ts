import { NextRequest, NextResponse } from 'next/server'
import { createClient } from '@supabase/supabase-js'
import { isUserAdmin } from '@/lib/auth/admin'

interface ErrorResponse {
  ok: false
  error: string
  message: string
}

interface WaitlistEntry {
  id: string
  email: string
  persona: string
  created_at: string
}

interface SuccessResponse {
  ok: true
  data: WaitlistEntry[]
  total: number
}

export async function GET(request: NextRequest): Promise<NextResponse<SuccessResponse | ErrorResponse>> {
  try {
    // Check if user is authenticated and is an admin
    const isAdmin = await isUserAdmin()
    
    if (!isAdmin) {
      return NextResponse.json(
        { ok: false, error: 'UNAUTHORIZED', message: 'Admin access required' } as ErrorResponse,
        { status: 403 }
      )
    }

    // Initialize Supabase client with service role key
    const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL
    const supabaseServiceKey = process.env.SUPABASE_SERVICE_ROLE_KEY

    if (!supabaseUrl || !supabaseServiceKey) {
      console.error('[Admin Waitlist] Missing Supabase configuration')
      return NextResponse.json(
        { ok: false, error: 'CONFIG_ERROR', message: 'Configuration error' } as ErrorResponse,
        { status: 500 }
      )
    }

    const supabase = createClient(supabaseUrl, supabaseServiceKey, {
      auth: {
        autoRefreshToken: false,
        persistSession: false
      }
    })

    // Parse query parameters
    const searchParams = request.nextUrl.searchParams
    const persona = searchParams.get('persona')
    const search = searchParams.get('search')
    const sort = searchParams.get('sort') || 'newest'
    const limit = parseInt(searchParams.get('limit') || '100')
    const offset = parseInt(searchParams.get('offset') || '0')

    // Build query
    let query = supabase
      .from('waitlist_submissions')
      .select('*', { count: 'exact' })

    // Apply filters
    if (persona && persona !== 'all') {
      query = query.eq('persona', persona)
    }

    if (search) {
      query = query.ilike('email', `%${search}%`)
    }

    // Apply sorting
    query = query.order('created_at', { ascending: sort === 'oldest' })

    // Apply pagination
    query = query.range(offset, offset + limit - 1)

    const { data, error, count } = await query

    if (error) {
      console.error('[Admin Waitlist] Database error:', error)
      return NextResponse.json(
        { ok: false, error: 'DATABASE_ERROR', message: 'Unable to fetch waitlist entries' } as ErrorResponse,
        { status: 500 }
      )
    }

    return NextResponse.json(
      { 
        ok: true, 
        data: data || [], 
        total: count || 0 
      } as SuccessResponse,
      { status: 200 }
    )

  } catch (error) {
    console.error('[Admin Waitlist] Unexpected error:', error)
    return NextResponse.json(
      { ok: false, error: 'INTERNAL_ERROR', message: 'An unexpected error occurred' } as ErrorResponse,
      { status: 500 }
    )
  }
}