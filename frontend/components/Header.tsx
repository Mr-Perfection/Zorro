import Link from 'next/link'
import ThemeToggle from './ThemeToggle'

export default function Header() {
  return (
    <header className="sticky top-0 z-40 backdrop-blur supports-[backdrop-filter]:bg-white/70 bg-white/80 border-b border-zinc-200 dark:bg-zinc-950/80 dark:border-zinc-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link href="#" className="flex items-center gap-2 group">
          <span className="inline-flex h-8 w-8 rounded-lg bg-[var(--zorro-green)] text-white items-center justify-center font-black">Z</span>
          <span className="font-display text-xl font-semibold tracking-tight">Zorro</span>
        </Link>
        <nav className="hidden md:flex items-center gap-6 text-sm">
          <a href="#features" className="hover:text-black text-zinc-700 dark:text-zinc-300">Features</a>
          <a href="#how" className="hover:text-black text-zinc-700 dark:text-zinc-300">How it works</a>
          <a href="#pricing" className="hover:text-black text-zinc-700 dark:text-zinc-300">Pricing</a>
          <a href="https://github.com/TauricResearch/TradingAgents" target="_blank" rel="noopener noreferrer" className="hover:text-black text-zinc-700 dark:text-zinc-300">TradingAgents</a>
        </nav>
        <div className="flex items-center gap-3">
          <ThemeToggle />
          <a href="#pricing" className="inline-flex items-center justify-center rounded-xl bg-[var(--zorro-green)] px-4 py-2 text-sm font-semibold text-black shadow-sm hover:opacity-90 focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[var(--zorro-green)]">Get Early Access</a>
        </div>
      </div>
    </header>
  )
}