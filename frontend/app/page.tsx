import Header from '@/components/Header'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import SignupForm from '@/components/SignupForm'

export default function Page() {
  // Define arrays for repeated sections
  const features = [
    { icon: '⚡', title: 'Zero Infrastructure Setup', desc: 'Start building with REST, WebSocket, and Python SDK. No servers to manage.' },
    { icon: '🧠', title: 'Research-Backed Multi-Agent AI', desc: 'Built on the TradingAgents architecture with customizable roles & tools.' },
    { icon: '🛠️', title: 'Developer-First API & SDKs', desc: 'Clean interfaces, clear docs, and CLI for fast iteration.' },
    { icon: '💸', title: 'Cost Optimization for LLM Usage', desc: 'Track and control token spend with built-in metering.' },
  ]

  const steps = [
    { num: '1', title: 'Configure', desc: 'Set up agents via workflow UI or APIs. Define research → strategy → execution.' },
    { num: '2', title: 'Build', desc: 'Customize tasks, tools, and prompts. Backtest with historical data sources.' },
    { num: '3', title: 'Trigger', desc: 'Execute via webhook or SDK.' },
  ]

  const targets = [
    { title: 'Quant Developers', desc: 'Prototype and deploy multi-agent strategies without standing up infra.' },
    { title: 'Algo Traders', desc: 'Automate research-to-execution pipelines and monitor every decision.' },
    { title: 'Fintech Startups', desc: 'Ship AI-driven trading features without hiring an ML platform team.' },
  ]

  const pricing = [
    {
      name: 'Free',
      price: '',
      desc: 'Get started and experiment.',
      features: ['1 pre-configured workflow', 'Bring your own model provider keys (e.g., OpenAI)', 'SDK & REST access'],
      featured: false,
    },
    {
      name: 'Pro',
      price: '$20/mo',
      desc: 'Build custom, production workflows.',
      features: ['Unlimited custom workflows', '$20 usage credit, pay-as-you-go after', 'Advanced monitoring & cost controls'],
      featured: true,
    },
    {
      name: 'Enterprise',
      price: '',
      desc: 'Scale securely with support.',
      features: ['Unlimited workflows & users', 'Dedicated support & SSO', 'Custom data & compliance options'],
      featured: false,
    },
  ]

  return (
    <div className="min-h-screen bg-white text-zinc-900 dark:bg-zinc-950 dark:text-zinc-100">
      <Header />

      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 pointer-events-none from-zinc-50/60 to-transparent dark:from-zinc-900/20"></div>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <h1 className="font-display text-5xl sm:text-5xl font-bold leading-tight text-zinc-900 dark:text-white">
                Deploy AI Trading Agents<br />
                in <span className="text-[var(--zorro-green)]">Minutes</span> — Not Months
              </h1>
              <p className="mt-6 text-lg dark:text-zinc-400 max-w-2xl">
                Build, run, and scale AI-powered trading workflows and APIs without 
                managing infrastructure. Zorro is a developer-first platform on top of{' '}
                <span className="font-semibold">TradingAgents</span> — customizable workflows, 
                historical backtesting, and real-time monitoring included.
              </p>
              <div className="mt-8 flex flex-wrap gap-4">
                <Button 
                  asChild
                  size="lg"
                  className="bg-[var(--zorro-green)] hover:bg-[var(--zorro-green)]/90 text-black font-semibold rounded-full px-8 py-3"
                >
                  <a href="#signup">Get Early Access</a>
                </Button>
                <Button 
                  asChild
                  size="lg"
                  variant="outline"
                  className="border-zinc-300 dark:border-zinc-600 bg-transparent hover:bg-zinc-100 dark:hover:bg-zinc-900 text-black dark:text-white rounded-full px-8 py-3"
                >
                  <a href="https://arxiv.org/pdf/2412.20138" target="_blank" rel="noopener noreferrer">
                    Read the TradingAgents paper
                  </a>
                </Button>
              </div>
              <p className="mt-6 text-xs text-zinc-500 dark:text-zinc-500">
                Zorro is an AI-powered trading workflow platform for informational purposes only. Not financial advice.
              </p>
            </div>

            {/* Hero visual: code + animated workflow */}
            <div className="relative">
              <div className="rounded-2xl border border-zinc-200 dark:border-zinc-800 shadow-lg overflow-hidden bg-zinc-950 text-zinc-100">
                <div className="px-4 py-3 border-b border-zinc-800 flex items-center gap-2">
                  <span className="h-3 w-3 rounded-full bg-rose-500"></span>
                  <span className="h-3 w-3 rounded-full bg-amber-500"></span>
                  <span className="h-3 w-3 rounded-full bg-emerald-500"></span>
                  <span className="ml-auto text-xs text-zinc-400">/examples/python.py</span>
                </div>
                <pre className="p-5 text-sm overflow-x-auto font-mono"><code>{`# Trigger a Zorro workflow from Python
from zorro import Client
client = Client(api_key="YOUR_API_KEY")

workflow_id = "research_strategy_execution"
payload = {"symbol": "TSLA", "date": "2025-07-07"}

result = client.workflows.trigger(workflow_id, payload)
print(result.summary)`}</code></pre>
              </div>

              {/* Animated workflow diagram */}
              <div className="mt-4 p-4 rounded-2xl border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900">
                <div className="grid grid-cols-3 items-center gap-4">
                  <div className="node text-center">
                    <div className="mx-auto h-14 w-14 rounded-2xl bg-[var(--zorro-green)]/15 flex items-center justify-center">
                      <span className="font-semibold text-sm">Research</span>
                    </div>
                    <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-1">News & Fundamentals</p>
                  </div>
                  <div className="node text-center" style={{animationDelay: '0.5s'}}>
                    <div className="mx-auto h-14 w-14 rounded-2xl bg-[var(--zorro-green)]/15 flex items-center justify-center">
                      <span className="font-semibold text-sm">Strategy</span>
                    </div>
                    <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-1">Signals & Risk</p>
                  </div>
                  <div className="node text-center" style={{animationDelay: '1s'}}>
                    <div className="mx-auto h-14 w-14 rounded-2xl bg-[var(--zorro-green)]/15 flex items-center justify-center">
                      <span className="font-semibold text-sm">Execute</span>
                    </div>
                    <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-1">Webhook / Broker</p>
                  </div>
                </div>
                <div className="mt-3 h-1 rounded-full bg-gradient-to-r from-[var(--zorro-green)] to-emerald-600"></div>
                <p className="mt-3 text-xs text-zinc-500 dark:text-zinc-400 text-center">Diagram inspired by TradingAgents schema. Animation is illustrative.</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Product overview */}
      <section className="py-16" id="overview">
        <div className="max-w-5xl mx-auto px-4">
          <h2 className="font-display text-3xl font-bold text-zinc-900 dark:text-white">From Idea to Live AI Trading in a Day</h2>
          <p className="mt-4 text-zinc-700 dark:text-zinc-300">
            Zorro removes orchestration headaches so you can focus on building strategies. 
            Configure multi-agent workflows, backtest on historical data, and trigger execution 
            via SDKs or webhooks — all with developer-first APIs and transparent monitoring.
          </p>
          <div className="mt-6">
            <Button 
              asChild
              className="bg-[var(--zorro-green)] hover:opacity-90 text-black font-semibold rounded-xl px-5 py-2.5"
            >
              <a href="#signup">Get Early Access</a>
            </Button>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-16 bg-zinc-100 dark:bg-zinc-900/50" id="features">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="font-display text-3xl font-bold text-zinc-900 dark:text-white">Why Developers Choose Zorro</h2>
          <div className="mt-10 grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, i) => (
              <div key={i} className="p-6 rounded-2xl border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-950">
                <div className="h-10 w-10 rounded-xl bg-[var(--zorro-green)]/15 flex items-center justify-center mb-3 text-lg">{feature.icon}</div>
                <h3 className="font-semibold text-zinc-900 dark:text-white">{feature.title}</h3>
                <p className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">{feature.desc}</p>
              </div>
            ))}
          </div>
          <div className="mt-8">
            <Button 
              asChild
              className="bg-[var(--zorro-green)] hover:opacity-90 text-black font-semibold rounded-xl px-5 py-2.5"
            >
              <a href="#signup">Get Early Access</a>
            </Button>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-16" id="how">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="font-display text-3xl font-bold text-zinc-900 dark:text-white">How It Works</h2>
          <div className="mt-10 grid lg:grid-cols-3 gap-6">
            {steps.map((step, i) => (
              <div key={i} className="p-6 rounded-2xl border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-950">
                <div className="h-10 w-10 rounded-xl bg-[var(--zorro-green)]/15 flex items-center justify-center mb-3 text-lg font-bold">{step.num}</div>
                <h3 className="font-semibold text-zinc-900 dark:text-white">{step.title}</h3>
                <p className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">{step.desc}</p>
              </div>
            ))}
          </div>
          <div className="mt-8">
            <Button 
              asChild
              className="bg-[var(--zorro-green)] hover:opacity-90 text-black font-semibold rounded-xl px-5 py-2.5"
            >
              <a href="#signup">Get Early Access</a>
            </Button>
          </div>
        </div>
      </section>

      {/* Who it's for */}
      <section className="py-16 bg-zinc-100 dark:bg-zinc-900/50" id="who">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="font-display text-3xl font-bold text-zinc-900 dark:text-white">Built for Developers, Quants, and Fintech Teams</h2>
          <div className="mt-10 grid md:grid-cols-3 gap-6">
            {targets.map((target, i) => (
              <div key={i} className="p-6 rounded-2xl border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-950">
                <h3 className="font-semibold text-zinc-900 dark:text-white">{target.title}</h3>
                <p className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">{target.desc}</p>
              </div>
            ))}
          </div>
          <div className="mt-8">
            <Button 
              asChild
              className="bg-[var(--zorro-green)] hover:opacity-90 text-black font-semibold rounded-xl px-5 py-2.5"
            >
              <a href="#signup">Get Early Access</a>
            </Button>
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section className="py-16" id="pricing">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="font-display text-3xl font-bold text-zinc-900 dark:text-white">Simple Pricing That Scales With You</h2>
          <div className="mt-10 grid md:grid-cols-3 gap-6">
            {pricing.map((plan, i) => (
              <div key={i} className={`p-6 rounded-2xl border ${plan.featured ? 'border-2 border-[var(--zorro-green)] shadow-sm' : 'border-zinc-200 dark:border-zinc-800'} bg-white dark:bg-zinc-950 flex flex-col`}>
                <h3 className="font-semibold text-lg text-zinc-900 dark:text-white">
                  {plan.name} {plan.price && <span className="text-zinc-500 dark:text-zinc-400 text-base">{plan.price}</span>}
                </h3>
                <p className="mt-1 text-sm text-zinc-600 dark:text-zinc-400">{plan.desc}</p>
                <ul className="mt-4 space-y-2 text-sm text-zinc-700 dark:text-zinc-300">
                  {plan.features.map((f, j) => (
                    <li key={j}>• {f}</li>
                  ))}
                </ul>
                <div className="mt-6">
                  <Button 
                    asChild
                    className="w-full bg-[var(--zorro-green)] hover:opacity-90 text-black font-semibold rounded-xl px-5 py-2.5"
                  >
                    <a href="#signup">Get Early Access</a>
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Signup / lead capture */}
      <section className="py-16 bg-zinc-100 dark:bg-zinc-900/50" id="signup">
        <div className="max-w-xl mx-auto px-4 text-center">
          <h2 className="font-display text-3xl font-bold text-zinc-900 dark:text-white">Start Building Your AI Trading Agent Today</h2>
          <p className="mt-3 text-zinc-700 dark:text-zinc-300">
            Join the waitlist for early access. We&apos;ll notify you when it&apos;s your turn.
          </p>
          <SignupForm />
          <p className="mt-3 text-xs text-zinc-500 dark:text-zinc-400">We respect your privacy. Unsubscribe anytime.</p>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-10 border-t border-zinc-200 dark:border-zinc-800">
        <div className="max-w-7xl mx-auto px-4 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <span className="inline-flex h-8 w-8 rounded-lg bg-[var(--zorro-green)] text-white items-center justify-center font-black">Z</span>
            <span className="font-display text-lg font-semibold tracking-tight">Zorro</span>
          </div>
          <nav className="flex items-center gap-6 text-sm">
            <Link href="/terms" className="text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-100">Terms of Use</Link>
            <Link href="/privacy" className="text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-100">Privacy Policy</Link>
          </nav>
        </div>
        <div className="max-w-7xl mx-auto px-4 mt-4 text-xs text-zinc-500 dark:text-zinc-400 text-center">
          Zorro is an AI-powered trading workflow platform for informational purposes only. Not financial advice.
        </div>
        <div className="max-w-7xl mx-auto px-4 mt-2 text-xs text-zinc-400 dark:text-zinc-500 text-center">
          © 2025 Zorro, Inc. All rights reserved.
        </div>
      </footer>
    </div>
  )
}