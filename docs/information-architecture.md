# Information Architecture - Zorro Daily

## Site Structure Overview

```
Zorro Daily (No Landing Page)
│
├── Authentication (Supabase)
│   ├── Sign In
│   │   ├── Google OAuth
│   │   └── Email/Password
│   └── Sign Up
│       ├── Google OAuth
│       └── Email Registration
│
├── Onboarding (New Users)
│   ├── Step 1: Persona Question
│   ├── Step 2: Stock Selection
│   └── Step 3: Discord Invite
│
├── Dashboard (Main Hub)
│   ├── Today's Report
│   ├── Current Stock Info
│   ├── Quick Actions
│   ├── Discord Button
│   └── Intercom Widget
│
├── Reports
│   ├── Latest Report (Full View)
│   └── Archive
│       ├── List View
│       ├── Search
│       └── Performance Metrics
│
└── Settings
    ├── Stock Management
    ├── Email Preferences (Fixed)
    └── Account Settings
```

---

## Page Hierarchy

### Level 0: Entry Points
- **Sign In/Sign Up** - Supabase Auth UI
- **Dashboard** - Main application hub (post-auth)

### Level 1: Core Pages
- **Onboarding Flow** - 3-step process for new users
- **Reports Archive** - Historical reports access
- **Settings** - User preferences and account management

### Level 2: Sub-Pages
- **Report Detail** - Full AI analysis view (shared across users)
- **Stock Change Modal** - Ticker selection interface
- **Account Management** - Profile and security settings

---

## Navigation Structure

### Primary Navigation (Dashboard)
```
┌─────────────────────────────────────┐
│  Logo    Today  Archive  Settings   │
├─────────────────────────────────────┤
│                                     │
│         Main Content Area           │
│                                     │
└─────────────────────────────────────┘
```

### Mobile Navigation
```
┌──────────────────┐
│  ☰  Zorro Daily  │  <- Hamburger menu
├──────────────────┤
│                  │
│   Content Area   │
│                  │
│                  │
│  [Intercom]      │  <- Fixed position
└──────────────────┘
```

---

## Content Organization

### Dashboard Content Zones

#### Zone 1: Header
- Navigation menu
- User profile dropdown
- Sign out (Supabase)

#### Zone 2: Hero Section (Today's Report)
- Stock ticker and current price
- BUY/HOLD/SELL recommendation
- Key metrics summary
- "View Full Report" CTA

#### Zone 3: Quick Actions
- Change Stock button
- Join Discord button
- View Archive link

#### Zone 4: Support
- Intercom chat widget (bottom-right)
- Help documentation link

### Report Content Structure (Shared)

#### Executive Summary
- Recommendation (BUY/HOLD/SELL)
- Confidence score
- Top 3 driving factors
- Risk level

#### AI Analysis Sections
1. **Fundamental Analysis**
   - Financial health metrics
   - Earnings outlook
   - Valuation assessment

2. **Technical Analysis**
   - Price patterns
   - Support/resistance levels
   - Momentum indicators

3. **Sentiment Analysis**
   - Social media sentiment
   - News sentiment
   - Reddit discussion trends

4. **Risk Assessment**
   - Key risks to monitor
   - Stop-loss recommendations
   - Position sizing guidance

#### Action Items
- Entry points
- Exit strategy
- Key levels to watch
- Next catalyst events

---

## Data Structure (Supabase)

### User Data (Managed by Supabase Auth)
```
auth.users {
  id: UUID (Supabase managed)
  email: string
  provider: string (google/email)
  created_at: timestamp
  last_sign_in_at: timestamp
}

profiles {
  id: UUID (references auth.users)
  persona_type: enum
  created_at: timestamp
  updated_at: timestamp
}
```

### Subscription Data
```
subscriptions {
  id: UUID
  user_id: UUID (references auth.users)
  stock_symbol: string
  is_paused: boolean
  created_at: timestamp
  updated_at: timestamp
}
```

### Report Data (Shared Across Users)
```
reports {
  id: UUID
  stock_symbol: string
  date: date (UNIQUE with stock_symbol)
  recommendation: enum (BUY/HOLD/SELL)
  content: JSONB {
    executive_summary
    fundamental_analysis
    technical_analysis
    sentiment_analysis
    risk_assessment
    action_items
  }
  generated_at: timestamp
}
-- UNIQUE INDEX on (stock_symbol, date) for report reuse
```

### User Report Tracking
```
user_reports {
  id: UUID
  user_id: UUID (references auth.users)
  report_id: UUID (references reports)
  delivered_at: timestamp
  opened_at: timestamp
  engagement_time: integer
}
```

### Report Reuse Strategy (MVP)
- **One report per stock per day** (shared by all users)
- **Generation**: Once at 5 AM EST for all tracked stocks
- **Delivery**: 8 AM EST to all subscribers of that stock
- **Storage**: Reports cached and reused for same ticker requests
- **Future**: Personalized reports based on user persona and preferences

---

## URL Structure

### Public Routes
- `/` → Redirects to `/auth`
- `/auth` → Supabase Auth UI (signin/signup)
- `/auth/callback` → OAuth callback handler

### Protected Routes (Require Auth)
- `/dashboard` → Main dashboard
- `/reports` → Reports archive
- `/reports/:id` → Individual report (shared)
- `/settings` → User settings
- `/onboarding` → New user flow

### API Routes (FastAPI Backend)
- `/api/auth/*` → Supabase auth proxy
- `/api/reports/*` → Report data
- `/api/stocks/*` → Stock validation
- `/api/user/*` → User management

---

## Supabase Integration

### Authentication Flow
```
User → Supabase Auth UI → OAuth/Email → Session → Dashboard
```

### Database Access
```
Frontend → Supabase Client → Row Level Security → Database
Backend → Supabase Admin → Database (for report generation)
```

### Real-time Subscriptions
```
supabase
  .from('reports')
  .on('INSERT', handleNewReport)
  .subscribe()
```

### Row Level Security (RLS)
```sql
-- Users can only see their own subscriptions
CREATE POLICY "Users can view own subscriptions" 
ON subscriptions FOR SELECT 
USING (auth.uid() = user_id);

-- Reports are public to authenticated users
CREATE POLICY "Authenticated users can view reports" 
ON reports FOR SELECT 
TO authenticated 
USING (true);
```

---

## Component Hierarchy

### Shared Components
```
<Layout>
  <Header>
    <Navigation />
    <UserMenu /> {/* Supabase session */}
  </Header>
  
  <Main>
    {page-specific content}
  </Main>
  
  <Footer>
    <Discord Link />
    <Support Link />
  </Footer>
  
  <IntercomWidget />
</Layout>
```

### Page-Specific Components
```
Dashboard
├── ReportCard (Shared report for ticker)
├── StockTicker (Current Stock)
├── QuickActions (Buttons)
└── PerformanceWidget (Success Rate)

Reports Archive
├── ReportList (Shared reports)
├── SearchBar
├── FilterOptions
└── Pagination

Settings
├── StockManager
├── EmailSettings (Fixed for MVP)
└── AccountSettings (Supabase profile)
```

---

## Mobile Information Architecture

### Screen Priority (Top to Bottom)
1. **Today's Recommendation** - Most important
2. **Stock Info** - Current tracking
3. **Full Report Link** - Primary CTA
4. **Discord/Support** - Community access
5. **Archive/Settings** - Secondary features

### Touch Targets
- Minimum 44x44px for all interactive elements
- Primary CTAs: 56px height
- Spacing between targets: 8px minimum

### Gesture Support
- Swipe left/right: Navigate reports
- Pull down: Refresh dashboard
- Long press: Quick actions menu

---

## Performance Considerations

### Critical Path with Supabase
1. Check Supabase session
2. Load user profile
3. Fetch today's shared report
4. Render dashboard
5. Lazy load archive

### Caching Strategy
- **Reports**: Shared and cached for 24 hours
- **User data**: Supabase session cache
- **Stock prices**: Real-time (no cache)
- **Static assets**: Long-term cache

### Report Generation Optimization
```
Daily at 5 AM EST:
1. Get unique stock symbols from all subscriptions
2. Generate ONE report per symbol
3. Store in reports table
4. At 8 AM, send emails linking to shared reports
```

### Loading Priority
1. Supabase auth check
2. Above-the-fold content
3. Intercom widget
4. Report archive
5. Discord integration

---

## Accessibility Structure

### ARIA Landmarks
- `<nav role="navigation">`
- `<main role="main">`
- `<aside role="complementary">` (Intercom)

### Heading Hierarchy
- H1: Page title (one per page)
- H2: Section headers
- H3: Sub-section headers
- H4: Card titles

### Focus Management
- Skip to main content link
- Logical tab order
- Focus visible indicators
- Keyboard navigation support

---

## Content Governance

### Update Frequency
- **Reports**: Daily per stock (weekdays, 5 AM EST generation)
- **Stock prices**: Real-time during market hours
- **Performance metrics**: Daily calculation
- **User settings**: Immediate sync via Supabase

### Content Ownership
- **Reports**: Shared across users (MVP), personalized later
- **User data**: User-owned, GDPR compliant via Supabase
- **Community content**: Discord-managed
- **Support content**: Intercom knowledge base

### Report Efficiency (MVP)
- **AAPL requested by 100 users** = 1 report generated
- **Cost savings**: ~99% reduction in AI API calls
- **Future**: Persona-based variations of base report