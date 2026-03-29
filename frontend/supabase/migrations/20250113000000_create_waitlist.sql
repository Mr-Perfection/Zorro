-- Create waitlist_submissions table with RLS enabled
-- This migration creates a secure waitlist table for collecting early access signups

-- Create persona enum type
CREATE TYPE waitlist_persona AS ENUM (
  'quant_dev',
  'trader',
  'engineer',
  'startup_founder',
  'other'
);

-- Create the waitlist table
CREATE TABLE IF NOT EXISTS public.waitlist_submissions (
  -- Primary key
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  -- Required fields
  email TEXT NOT NULL UNIQUE,
  consent BOOLEAN NOT NULL DEFAULT false,
  
  -- Optional fields
  persona waitlist_persona,
  use_case TEXT,
  
  -- UTM tracking fields
  utm_source TEXT,
  utm_medium TEXT,
  utm_campaign TEXT,
  
  -- Timestamps
  confirmed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  
  -- Constraints
  CONSTRAINT valid_email CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
  CONSTRAINT use_case_length CHECK (char_length(use_case) <= 1000)
);

-- Create index for performance
CREATE INDEX idx_waitlist_created_at ON public.waitlist_submissions(created_at DESC);

-- Enable Row Level Security
ALTER TABLE public.waitlist_submissions ENABLE ROW LEVEL SECURITY;

-- Create a restrictive policy (no public access by default)
-- The service role key bypasses RLS, so server-side insertions will work
-- No SELECT policy means public users cannot read the data
CREATE POLICY "Service role only insert" ON public.waitlist_submissions
  FOR INSERT
  TO service_role
  WITH CHECK (true);

-- Add helpful comment
COMMENT ON TABLE public.waitlist_submissions IS 'Stores waitlist signups for early access. Access restricted to service role only.';
COMMENT ON COLUMN public.waitlist_submissions.email IS 'User email address (unique, validated format)';
COMMENT ON COLUMN public.waitlist_submissions.persona IS 'User persona/role for segmentation';
COMMENT ON COLUMN public.waitlist_submissions.use_case IS 'How the user plans to use the platform';
COMMENT ON COLUMN public.waitlist_submissions.consent IS 'User consent to receive communications';
COMMENT ON COLUMN public.waitlist_submissions.utm_source IS 'Marketing attribution: traffic source';
COMMENT ON COLUMN public.waitlist_submissions.utm_medium IS 'Marketing attribution: medium';
COMMENT ON COLUMN public.waitlist_submissions.utm_campaign IS 'Marketing attribution: campaign name';