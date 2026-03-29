'use client'

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import WaitlistForm from "./WaitlistForm"
import { analytics } from "@/lib/analytics"

interface WaitlistModalProps {
  open: boolean
  onOpenChange: (open: boolean) => void
}

export default function WaitlistModal({ open, onOpenChange }: WaitlistModalProps) {
  const handleSuccess = () => {
    // Track successful submission closure
    analytics.trackModalClose('success')
    
    // Close modal after successful submission
    setTimeout(() => {
      onOpenChange(false)
    }, 2000) // Give user time to see success message
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[600px] max-h-[90vh] overflow-y-auto bg-white dark:bg-zinc-950 border-zinc-200 dark:border-zinc-800">
        <DialogHeader>
          <DialogTitle className="font-display text-2xl text-zinc-900 dark:text-white">
            Get Early Access to Zorro
          </DialogTitle>
          <DialogDescription className="text-zinc-600 dark:text-zinc-400">
            Join the waitlist to be among the first to deploy AI trading agents in minutes.
            We&apos;ll notify you when it&apos;s your turn.
          </DialogDescription>
        </DialogHeader>
        <div className="mt-4">
          <WaitlistForm onSuccess={handleSuccess} />
        </div>
      </DialogContent>
    </Dialog>
  )
}