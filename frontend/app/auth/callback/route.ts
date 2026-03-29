import { createClient } from '@/lib/supabase/server'
import { NextResponse } from 'next/server'
import { type NextRequest } from 'next/server'

export async function GET(request: NextRequest) {
  const requestUrl = new URL(request.url)
  const code = requestUrl.searchParams.get('code')
  // const next = requestUrl.searchParams.get('next') ?? '/' // Reserved for future use

  if (code) {
    const supabase = await createClient()
    
    // Exchange the code for a session
    const { error } = await supabase.auth.exchangeCodeForSession(code)
    
    if (!error) {
      // Get the user to check if they're new
      const { data: { user } } = await supabase.auth.getUser()
      
      if (user) {
        // Check if user has completed onboarding
        // For now, we'll check if they have user metadata set
        const hasCompletedOnboarding = user.user_metadata?.persona || user.user_metadata?.selected_stock
        
        // Redirect to onboarding for new users, dashboard for existing
        const redirectTo = hasCompletedOnboarding ? '/dashboard' : '/onboarding'
        
        return NextResponse.redirect(new URL(redirectTo, requestUrl.origin))
      }
    }
  }

  // Return the user to an error page with instructions
  return NextResponse.redirect(new URL('/auth/error?error=Could not authenticate user', requestUrl.origin))
}