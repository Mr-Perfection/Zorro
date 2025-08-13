// Analytics utility for tracking events
// Supports multiple analytics providers

class Analytics {
  private initialized = false

  init() {
    if (this.initialized) return
    
    // Initialize analytics providers here
    // Example: Google Analytics, Plausible, PostHog, etc.
    
    if (typeof window !== 'undefined') {
      // Google Analytics 4
      const windowWithGtag = window as Window & { gtag?: (...args: unknown[]) => void }
      if (windowWithGtag.gtag) {
        console.log('Google Analytics initialized')
      }
      
      // Plausible
      const windowWithPlausible = window as Window & { plausible?: (...args: unknown[]) => void }
      if (windowWithPlausible.plausible) {
        console.log('Plausible Analytics initialized')
      }
      
      // PostHog
      const windowWithPosthog = window as Window & { posthog?: { capture: (...args: unknown[]) => void } }
      if (windowWithPosthog.posthog) {
        console.log('PostHog Analytics initialized')
      }
    }
    
    this.initialized = true
  }

  track(event: string, properties?: Record<string, unknown>) {
    if (typeof window === 'undefined') return
    
    // Log to console in development
    if (process.env.NODE_ENV === 'development') {
      console.log('[Analytics]', event, properties)
    }
    
    // Google Analytics 4
    const windowWithGtag = window as Window & { gtag?: (...args: unknown[]) => void }
    if (windowWithGtag.gtag) {
      windowWithGtag.gtag('event', event, properties)
    }
    
    // Plausible
    const windowWithPlausible = window as Window & { plausible?: (event: string, options?: { props?: Record<string, unknown> }) => void }
    if (windowWithPlausible.plausible) {
      windowWithPlausible.plausible(event, { props: properties })
    }
    
    // PostHog
    const windowWithPosthog = window as Window & { posthog?: { capture: (event: string, properties?: Record<string, unknown>) => void } }
    if (windowWithPosthog.posthog) {
      windowWithPosthog.posthog.capture(event, properties)
    }
  }

  // Specific event tracking methods
  trackWaitlistSubmission(persona: string, useCase?: string, utmSource?: string) {
    this.track('waitlist_submitted', {
      persona,
      use_case_length: useCase?.length || 0,
      utm_source: utmSource || 'direct',
      timestamp: new Date().toISOString(),
    })
  }

  trackModalOpen(trigger: string) {
    this.track('waitlist_modal_opened', {
      trigger_button: trigger,
      timestamp: new Date().toISOString(),
    })
  }

  trackModalClose(reason: 'success' | 'cancel' | 'escape') {
    this.track('waitlist_modal_closed', {
      reason,
      timestamp: new Date().toISOString(),
    })
  }

  trackFormError(field: string, error: string) {
    this.track('waitlist_form_error', {
      field,
      error_message: error,
      timestamp: new Date().toISOString(),
    })
  }

  trackPageView(page: string) {
    this.track('page_view', {
      page_path: page,
      page_title: document.title,
      timestamp: new Date().toISOString(),
    })
  }
}

// Export singleton instance
export const analytics = new Analytics()

// Initialize on import
if (typeof window !== 'undefined') {
  analytics.init()
}