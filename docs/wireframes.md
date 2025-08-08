# Wireframes - Zorro Daily

## Overview
Detailed wireframes for all Zorro Daily pages using Tailwind CSS with Robinhood-inspired design system - balanced legal approach.

---

## 1. Authentication Page

### Desktop View
```
┌─────────────────────────────────────────────────────────────────┐
│ bg-zorro-black min-h-screen                                    │
│                                                                 │
│     ┌─────────────────────────────────────────┐                │
│     │         Zorro Daily Logo                 │                │
│     │         text-2xl font-bold text-white    │                │
│     └─────────────────────────────────────────┘                │
│                                                                 │
│     ┌─────────────────────────────────────────┐                │
│     │  bg-zorro-black-400 rounded-xl p-8       │                │
│     │  border border-zorro-gray-800            │                │
│     │                                           │                │
│     │  ┌───────────────────────────────────┐   │                │
│     │  │ "Start Your AI Trading Journey"    │   │                │
│     │  │ text-xl font-semibold text-white   │   │                │
│     │  └───────────────────────────────────┘   │                │
│     │                                           │                │
│     │  ┌───────────────────────────────────┐   │                │
│     │  │ [Google Icon] Continue with Google │   │                │
│     │  │ bg-white text-black py-3 px-6      │   │                │
│     │  │ rounded-lg font-semibold            │   │                │
│     │  └───────────────────────────────────┘   │                │
│     │                                           │                │
│     │  ─────────── OR ───────────              │                │
│     │                                           │                │
│     │  ┌───────────────────────────────────┐   │                │
│     │  │ Email Input                        │   │                │
│     │  │ bg-zorro-black-500 border          │   │                │
│     │  │ border-zorro-gray-700              │   │                │
│     │  └───────────────────────────────────┘   │                │
│     │                                           │                │
│     │  ┌───────────────────────────────────┐   │                │
│     │  │ Password Input                     │   │                │
│     │  │ bg-zorro-black-500 border          │   │                │
│     │  └───────────────────────────────────┘   │                │
│     │                                           │                │
│     │  ┌───────────────────────────────────┐   │                │
│     │  │      Sign In / Sign Up             │   │                │
│     │  │ bg-zorro-green text-black          │   │                │
│     │  │ py-3 px-6 rounded-lg font-bold     │   │                │
│     │  └───────────────────────────────────┘   │                │
│     │                                           │                │
│     │  text-sm text-zorro-gray-500             │                │
│     │  "By continuing, you agree to our..."    │                │
│     └─────────────────────────────────────────┘                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Mobile View (max-w-md mx-auto px-4)
```
┌─────────────────────┐
│                     │
│   Zorro Daily       │
│   text-xl mt-12     │
│                     │
│ ┌─────────────────┐ │
│ │                 │ │
│ │ Auth Card       │ │
│ │ p-6 rounded-xl  │ │
│ │                 │ │
│ │ [Google Login]  │ │
│ │                 │ │
│ │ ──── OR ────    │ │
│ │                 │ │
│ │ [Email Input]   │ │
│ │                 │ │
│ │ [Password]      │ │
│ │                 │ │
│ │ [Sign In]       │ │
│ │                 │ │
│ └─────────────────┘ │
│                     │
└─────────────────────┘
```

---

## 2. Onboarding Flow (3 Steps)

### Step 1: Persona Identification
```
┌─────────────────────────────────────────────────────────────────┐
│ bg-zorro-black min-h-screen                                    │
│                                                                 │
│ ┌─────────────────────────────────────────────────────────────┐ │
│ │ Navigation Bar                                               │ │
│ │ bg-zorro-black border-b border-zorro-gray-800               │ │
│ │ ┌──────────┐                          ┌──────────────────┐  │ │
│ │ │Logo      │                          │ Step 1 of 3      │  │ │
│ │ └──────────┘                          └──────────────────┘  │ │
│ └─────────────────────────────────────────────────────────────┘ │
│                                                                 │
│     ┌─────────────────────────────────────────┐                │
│     │ max-w-2xl mx-auto px-4                   │                │
│     │                                           │                │
│     │ "Which best describes you?"              │                │
│     │ text-2xl font-bold text-white mb-8      │                │
│     │                                           │                │
│     │ ┌───────────────────────────────────┐    │                │
│     │ │ bg-zorro-black-400 p-6 rounded-xl  │    │                │
│     │ │ border-2 border-transparent        │    │                │
│     │ │ hover:border-zorro-green           │    │                │
│     │ │                                     │    │                │
│     │ │ 🎯 "New to investing"              │    │                │
│     │ │ "I want to learn the basics"       │    │                │
│     │ └───────────────────────────────────┘    │                │
│     │                                           │                │
│     │ ┌───────────────────────────────────┐    │                │
│     │ │ bg-zorro-black-400 p-6 rounded-xl  │    │                │
│     │ │ "Casual investor"                  │    │                │
│     │ │ "Growing savings safely"           │    │                │
│     │ └───────────────────────────────────┘    │                │
│     │                                           │                │
│     │ ┌───────────────────────────────────┐    │                │
│     │ │ "Active trader"                    │    │                │
│     │ │ "Seeking better tools"             │    │                │
│     │ └───────────────────────────────────┘    │                │
│     │                                           │                │
│     │ ┌───────────────────────────────────┐    │                │
│     │ │ "Building wealth"                  │    │                │
│     │ │ "No time for research"             │    │                │
│     │ └───────────────────────────────────┘    │                │
│     └─────────────────────────────────────────┘                │
│                                                                 │
│     Progress Bar: [████░░░░░░] 33%                             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Step 2: Stock Selection
```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│     "Which stock would you like to follow?"                    │
│     text-2xl font-bold text-white                              │
│                                                                 │
│     ┌─────────────────────────────────────────┐                │
│     │ Search Bar                               │                │
│     │ bg-zorro-black-500 border rounded-lg     │                │
│     │ px-4 py-3 w-full                         │                │
│     │ 🔍 "Search ticker or company name..."    │                │
│     └─────────────────────────────────────────┘                │
│                                                                 │
│     "Popular Choices"                                          │
│     text-sm text-zorro-gray-500 mb-4                          │
│                                                                 │
│     ┌──────────┐ ┌──────────┐ ┌──────────┐                    │
│     │  NVDA    │ │  AAPL    │ │  TSLA    │                    │
│     │  +2.4%   │ │  +1.2%   │ │  -0.8%   │                    │
│     └──────────┘ └──────────┘ └──────────┘                    │
│                                                                 │
│     ┌──────────┐ ┌──────────┐ ┌──────────┐                    │
│     │  AMZN    │ │  GOOGL   │ │  MSFT    │                    │
│     │  +0.9%   │ │  +1.8%   │ │  +0.3%   │                    │
│     └──────────┘ └──────────┘ └──────────┘                    │
│                                                                 │
│     Selected: [NVDA - NVIDIA Corporation]                      │
│     bg-zorro-green/20 border-zorro-green p-4                   │
│                                                                 │
│     ┌──────────────┐                                           │
│     │   Continue   │ bg-zorro-green text-black                 │
│     └──────────────┘                                           │
│                                                                 │
│     Progress Bar: [████████░░] 66%                             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Step 3: Discord Community
```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│     "Join our trading community!"                              │
│     text-2xl font-bold text-white                              │
│                                                                 │
│     ┌─────────────────────────────────────────┐                │
│     │ bg-gradient-to-br from-[#5865F2]/20      │                │
│     │ to-[#5865F2]/10 rounded-xl p-8           │                │
│     │                                           │                │
│     │     [Discord Logo]                       │                │
│     │                                           │                │
│     │     "Connect with 10,000+ traders"       │                │
│     │     text-lg text-white mb-2              │                │
│     │                                           │                │
│     │     • Daily market discussions            │                │
│     │     • Share strategies                    │                │
│     │     • Get help from experts               │                │
│     │     • Exclusive insights                  │                │
│     │                                           │                │
│     │ ┌───────────────────────────────────┐    │                │
│     │ │   Join Discord Community           │    │                │
│     │ │   bg-[#5865F2] text-white          │    │                │
│     │ └───────────────────────────────────┘    │                │
│     └─────────────────────────────────────────┘                │
│                                                                 │
│     ┌───────────────────────────┐                              │
│     │   Skip for now            │ text-zorro-gray-500          │
│     └───────────────────────────┘                              │
│                                                                 │
│     Progress Bar: [████████████] 100%                          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Main Dashboard

### Desktop View
```
┌─────────────────────────────────────────────────────────────────┐
│ Navigation Bar                                                  │
│ ┌────────┬────────┬────────┬────────┬──────────┬────────────┐ │
│ │ Logo   │Today   │Reports │Settings│          │ 👤 Profile │ │
│ └────────┴────────┴────────┴────────┴──────────┴────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│ Container: max-w-7xl mx-auto px-4 py-8                         │
│                                                                 │
│ ┌─────────────────────────────────┬───────────────────────────┐ │
│ │ Main Content (lg:col-span-2)    │ Sidebar (lg:col-span-1)   │ │
│ │                                  │                           │ │
│ │ ┌──────────────────────────────┐│ ┌───────────────────────┐ │ │
│ │ │ Today's AI Report             ││ │ Your Stock            │ │ │
│ │ │ bg-zorro-black-400 p-6        ││ │ bg-zorro-black-400    │ │ │
│ │ │                                ││ │                       │ │ │
│ │ │ NVDA                          ││ │ NVDA    [Change]      │ │ │
│ │ │ $482.37                       ││ │ $482.37               │ │ │
│ │ │ +12.45 (+2.65%) ↑             ││ │ +2.65% Today          │ │ │
│ │ │                                ││ │                       │ │ │
│ │ │ [BUY] AI Sentiment            ││ │ Volume: 45.2M         │ │ │
│ │ │ Confidence: 87%               ││ │ Mkt Cap: $1.2T        │ │ │
│ │ │                                ││ │ P/E: 65.3             │ │ │
│ │ │ Key Factors:                  ││ └───────────────────────┘ │ │
│ │ │ • AI chip demand surge        ││                           │ │
│ │ │ • Datacenter growth            ││ ┌───────────────────────┐ │ │
│ │ │ • Strong technicals            ││ │ Quick Actions         │ │ │
│ │ │                                ││ │                       │ │ │
│ │ │ [View Full Report →]           ││ │ [📊 View Reports]     │ │ │
│ │ └──────────────────────────────┘││ │ [⚙️ Settings]         │ │ │
│ │                                  ││ │ [💬 Discord]          │ │ │
│ │ ┌──────────────────────────────┐││ └───────────────────────┘ │ │
│ │ │ Performance Track             ││                           │ │
│ │ │                                ││ ┌───────────────────────┐ │ │
│ │ │ Success Rate: 78%             ││ │ Community             │ │ │
│ │ │ Best Call: +34% (TSLA)        ││ │                       │ │ │
│ │ │ Active Since: Nov 2024         ││ │ Join 10,000+ traders  │ │ │
│ │ └──────────────────────────────┘││ │ [Join Discord]        │ │ │
│ └──────────────────────────────────┴┴───────────────────────────┘ │
│                                                                 │
│ [Intercom Chat Widget] - bottom-right-4 fixed                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Mobile View
```
┌──────────────────────┐
│ Sticky Header        │
│ ┌──────┬──────────┐  │
│ │ ☰    │Zorro Daily│ │
│ └──────┴──────────┘  │
├──────────────────────┤
│                      │
│ Today's Report       │
│ ┌──────────────────┐ │
│ │ NVDA             │ │
│ │ $482.37          │ │
│ │ +2.65% ↑         │ │
│ │                  │ │
│ │ [BUY] AI Signal  │ │
│ │ Confidence: 87%  │ │
│ │                  │ │
│ │ [Full Report →]  │ │
│ └──────────────────┘ │
│                      │
│ Quick Actions        │
│ ┌──────────────────┐ │
│ │ [Change Stock]   │ │
│ │ [Join Discord]   │ │
│ │ [View Archive]   │ │
│ └──────────────────┘ │
│                      │
│ Performance          │
│ ┌──────────────────┐ │
│ │ Success: 78%     │ │
│ │ Best: +34%       │ │
│ └──────────────────┘ │
│                      │
├──────────────────────┤
│ Bottom Nav           │
│ [🏠] [📊] [⚙️]      │
└──────────────────────┘
```

---

## 4. Report Detail View

```
┌─────────────────────────────────────────────────────────────────┐
│ Navigation with Back Button                                     │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ [← Back] AI Analysis Report - NVDA - Dec 20, 2024        │   │
│ └──────────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│ max-w-4xl mx-auto px-4 py-8                                   │
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Executive Summary                                        │   │
│ │ bg-gradient-to-br from-zorro-green/20 to-transparent    │   │
│ │                                                          │   │
│ │ ┌──────────────────────┐  NVIDIA Corporation (NVDA)     │   │
│ │ │ AI Sentiment: BUY    │  Current Price: $482.37        │   │
│ │ └──────────────────────┘  Today's Change: +$12.45 (+2.65%)│ │
│ │                                                          │   │
│ │ Confidence Score (AI Estimate): [████████░░] 87%        │   │
│ │ _Model-based estimate across market factors_             │   │
│ │                                                          │   │
│ │ Top 3 Factors:                                          │   │
│ │ 1. AI chip demand exceeding supply                      │   │
│ │ 2. Datacenter revenue growth +40% QoQ                   │   │
│ │ 3. Technical breakout above resistance                  │   │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Tab Navigation                                           │   │
│ │ [Fundamental] [Technical] [Sentiment] [Risk]            │   │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Fundamental Analysis                                     │   │
│ │ bg-zorro-black-400 rounded-xl p-6                        │   │
│ │                                                          │   │
│ │ Financial Health: ████████████ Excellent                │   │
│ │                                                          │   │
│ │ • Revenue Growth: +40% YoY                              │   │
│ │ • Profit Margins: 36.7% (expanding)                     │   │
│ │ • Free Cash Flow: $28.9B                                │   │
│ │ • Debt/Equity: 0.42 (healthy)                           │   │
│ │                                                          │   │
│ │ [Chart: Revenue Trend]                                  │   │
│ │ bg-zorro-black-500 rounded-lg h-48                      │   │
│ │ _Note: Past performance does not guarantee future results_│ │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Suggested Trade Scenarios                                │   │
│ │ bg-zorro-green/10 border-l-4 border-zorro-green         │   │
│ │                                                          │   │
│ │ Entry Range (Model-Derived):                            │   │
│ │ • Primary: $475–480                                     │   │
│ │ • Secondary: $470–475 (on pullback)                     │   │
│ │                                                          │   │
│ │ Hypothetical Exit Targets:                              │   │
│ │ • Target 1: $510 (+5.8%)                                │   │
│ │ • Target 2: $525 (+8.9%)                                │   │
│ │ • Stop Loss: $465 (-3.5%)                               │   │
│ │                                                          │   │
│ │ Suggested Allocation: 2–3% of total portfolio           │   │
│ │ _Not a recommendation. Example scenario only._          │   │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Disclaimer                                               │   │
│ │ text-xs text-zorro-gray-500 italic                       │   │
│ │ This report is AI-generated and provided for             │   │
│ │ informational and educational purposes only.             │   │
│ │ It does not constitute financial, investment,            │   │
│ │ or trading advice. Always consult a licensed             │   │
│ │ financial advisor before making investment decisions.    │   │
│ │ Past performance is not indicative of future results.    │   │
│ │                                                          │   │
│ │ View full Terms of Use & Privacy Policy →                │   │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Settings Page

```
┌─────────────────────────────────────────────────────────────────┐
│ Settings                                                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Stock Management                                         │   │
│ │ bg-zorro-black-400 rounded-xl p-6                        │   │
│ │                                                          │   │
│ │ Currently Following:                                     │   │
│ │ ┌────────────────────────────────────────────┐           │   │
│ │ │ NVDA - NVIDIA Corporation                  │           │   │
│ │ │ bg-zorro-black-500 p-4 rounded-lg          │           │   │
│ │ │ [Change Stock]                             │           │   │
│ │ └────────────────────────────────────────────┘           │   │
│ │                                                          │   │
│ │ History:                                                 │   │
│ │ • AAPL (Nov 15 - Dec 1)                                 │   │
│ │ • TSLA (Oct 20 - Nov 14)                                │   │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Email Settings (MVP - Fixed)                             │   │
│ │ bg-zorro-black-400 rounded-xl p-6                        │   │
│ │                                                          │   │
│ │ Delivery Time: 8:00 AM EST (Fixed for MVP)              │   │
│ │ Complexity: Intermediate (Fixed for MVP)                │   │
│ │ Frequency: Weekdays Only                                │   │
│ │                                                          │   │
│ │ Email Status: [Toggle On/Off]                           │   │
│ │ □ Pause email delivery                                  │   │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Account Settings                                         │   │
│ │                                                          │   │
│ │ Email: user@example.com                                 │   │
│ │ Provider: Google                                        │   │
│ │ Member Since: Dec 1, 2024                               │   │
│ │                                                          │   │
│ │ [Sign Out] text-zorro-red                               │   │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 6. Email Template

```
┌─────────────────────────────────────────────────────────────────┐
│ Email Client Preview                                           │
│                                                                 │
│ From: Zorro Daily <insights@zorrodaily.com>                    │
│ Subject: 🎯 NVDA AI Analysis - Your Daily Report               │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ Dark Background (#000000)                                │   │
│ │ Max-width: 600px, margin: 0 auto                        │   │
│ │                                                          │   │
│ │ ┌────────────────────────────────────────────────────┐   │   │
│ │ │ Header                                             │   │   │
│ │ │ padding: 24px, bg: #000000                         │   │   │
│ │ │                                                    │   │   │
│ │ │ [Zorro Daily Logo]                                 │   │   │
│ │ │ Your AI Trading Intelligence                       │   │   │
│ │ └────────────────────────────────────────────────────┘   │   │
│ │                                                          │   │
│ │ ┌────────────────────────────────────────────────────┐   │   │
│ │ │ Report Summary                                     │   │   │
│ │ │ bg: #1A1A1A, border-radius: 8px, padding: 16px    │   │   │
│ │ │                                                    │   │   │
│ │ │ [AI SENTIMENT: BUY] bg: rgba(0,200,5,0.2)         │   │   │
│ │ │                                                    │   │   │
│ │ │ NVDA - NVIDIA Corporation                          │   │   │
│ │ │ $482.37 (+2.65%)                                   │   │   │
│ │ │                                                    │   │   │
│ │ │ Confidence: 87%                                    │   │   │
│ │ │                                                    │   │   │
│ │ │ Top Factors:                                       │   │   │
│ │ │ • AI demand surge                                  │   │   │
│ │ │ • Strong technicals                                │   │   │
│ │ │ • Earnings beat                                    │   │   │
│ │ └────────────────────────────────────────────────────┘   │   │
│ │                                                          │   │
│ │ ┌────────────────────────────────────────────────────┐   │   │
│ │ │ CTA Button                                         │   │   │
│ │ │ text-align: center, padding: 20px                  │   │   │
│ │ │                                                    │   │   │
│ │ │ [View Full Report]                                 │   │   │
│ │ │ bg: #00C805, color: #000, padding: 12px 24px      │   │   │
│ │ │ border-radius: 8px, font-weight: 600              │   │   │
│ │ └────────────────────────────────────────────────────┘   │   │
│ │                                                          │   │
│ │ ┌────────────────────────────────────────────────────┐   │   │
│ │ │ Footer                                             │   │   │
│ │ │ border-top: 1px solid #333, padding-top: 16px     │   │   │
│ │ │                                                    │   │   │
│ │ │ Join our Discord | Get Support | Settings          │   │   │
│ │ │                                                    │   │   │
│ │ │ © 2024 Zorro Daily. AI-generated analysis for     │   │   │
│ │ │ educational purposes only. Not financial advice.  │   │   │
│ │ │ [Unsubscribe]                                      │   │   │
│ │ └────────────────────────────────────────────────────┘   │   │
│ └──────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Key Design Elements (Balanced Legal Approach)

### Legal Compliance 
- **AI Sentiment: BUY/SELL** - Clear but not overly aggressive
- **Confidence Score (AI Estimate)** with brief subtitle
- **Suggested Trade Scenarios** - Professional framing
- **Model-Derived** and **Hypothetical** labels where needed
- Single comprehensive disclaimer at bottom of detailed reports
- Subtle italicized notes (_Not a recommendation_) for key warnings
- Footer disclaimers in emails

### Visual Hierarchy
- Primary focus on data and analysis
- Legal elements present but not overwhelming
- Clean separation between content and disclaimers
- Professional tone maintained throughout

### Color Usage
- **Green (#00C805)**: Positive indicators, CTAs
- **Red (#FF5000)**: Negative values, stop losses
- **Gray (#8C8C8C)**: Secondary text, disclaimers
- **Black (#000000)**: Primary background
- **Dark Gray (#1A1A1A)**: Card surfaces

### Typography
- Headers: Bold, high contrast
- Body: Regular weight, good readability
- Disclaimers: Small, italic, low emphasis
- Numbers: Monospace for alignment

### Interactive Elements
- Hover states on all clickable elements
- Clear focus indicators for accessibility
- Smooth transitions (200-300ms)
- Touch-friendly targets on mobile

---

This balanced approach maintains necessary legal compliance while providing a clean, professional user experience that doesn't overwhelm users with excessive disclaimers.