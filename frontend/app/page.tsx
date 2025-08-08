import { redirect } from 'next/navigation'

export default function Home() {
  // Redirect to auth page for Zorro Daily
  redirect('/auth')
}
