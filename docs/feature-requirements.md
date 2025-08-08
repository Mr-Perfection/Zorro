# Feature Requirements - Zorro Daily

## Product Overview
Zorro Daily delivers AI-powered stock analysis via daily email newsletters, leveraging the existing TradingAgents multi-agent system to provide institutional-grade insights to retail investors.

**Note: Landing page skipped for MVP - focus on core dashboard and email functionality**

---

## Core Features (Simplified MVP)

### 1. User Registration & Onboarding
- **Authentication Options**
  - **Google Sign-In** (OAuth) - Recommended for quick onboarding
  - **Email Registration** - Manual signup with email/password
  - Email verification for manual signups
  
#### 1.1 Onboarding Flow
1. **Sign Up/Sign In** - Google OAuth or email
2. **Persona Question** - Single question about experience level
3. **Stock Selection** - Choose ticker to follow
4. **Discord Invite** - Join Zorro community
5. **Dashboard Access** - Immediate access with Intercom support

#### 1.2 Persona Identification
**Single Question**: "Which best describes your investing experience?"
- **Option A**: "I'm new to investing and want to learn" → *Overwhelmed Beginner*
- **Option B**: "I invest casually and want to grow my savings safely" → *Cautious Mid-Career Saver*  
- **Option C**: "I actively trade and seek better analysis tools" → *Experienced DIY Investor*
- **Option D**: "I'm building wealth but don't have time for research" → *Ambitious Young Professional*

**Purpose**: 
- Store persona type for future personalization
- Analytics on user segments
- MVP: Just collect the data, don't personalize yet

#### 1.3 Community Onboarding
- **Discord Invitation**
  - Auto-send invite link after registration
  - Display "Join our Discord" button on dashboard
  - Community for discussions and support

---

### 2. User Dashboard (Primary Interface)

#### 2.1 Main Dashboard View
- **Today's Report Section**
  - Featured display of latest AI analysis
  - Recommendation highlight (BUY/HOLD/SELL)
  - Key insights summary
  - Full report expand/collapse
  
- **Current Stock Tracking**
  - Large display of selected ticker (e.g., "Following: NVDA")
  - Current price and daily change
  - Quick stats (volume, market cap, P/E)
  - Confidence score display
  
- **Quick Actions Sidebar**
  - View All Reports button (routes to /reports)
  - Change Stock button (routes to /settings)
  - Settings button (routes to /settings)

#### 2.2 Report Archive
- **Historical Reports List**
  - Chronological list of past reports with pagination (5 items per page)
  - Date badge with day/date/month display
  - Stock symbol and recommendation
  - Click to view full report
  - Download as PDF option (future)
  
- **Filtering Options**
  - Sentiment filter: All, Buy, Sell, Hold
  - Date range filter:
    - All Time
    - Last 7 Days
    - Last 30 Days
    - Last 90 Days
    - Custom date range picker
  
- **Statistics Display**
  - Total reports count
  - Buy signals count
  - Sell signals count

#### 2.3 Settings Panel
- **Stock Management**
  - Change tracked stock symbol
  - Symbol search with validation
  - History of tracked stocks with pagination (3 items per page)
  - Display of stock period tracked
  
- **Email Settings (MVP Fixed)**
  - **Delivery Time**: 8 AM EST (fixed for MVP)
  - **Complexity**: Intermediate level (fixed for MVP)
  - **Frequency**: Daily, Monday-Friday (no weekends)
  - Option to pause/resume emails
  
- **Account Settings**
  - Update email address (if not using Google auth)
  - Change password (for email users)
  - Manage notifications

#### 2.4 Pro Upgrade (Beta)
- **Pro Features CTA** ($5.99/month)
  - Prominent gradient card display on dashboard
  - Beta label to gauge interest
  - Features promised:
    - Link brokerage accounts (Robinhood, E*TRADE, TD Ameritrade)
    - Track unlimited stock symbols
    - Portfolio performance analytics
    - Personalized AI recommendations for holdings
  - Join Beta Waitlist button (collects interest, no payment)
  - Visual design with lock icon and sparkles icon
  - Green gradient background for emphasis
  
#### 2.5 Support & Community
- **Intercom Chat Widget**
  - Available on all dashboard pages
  - Direct support for questions
  - Feature requests and feedback
  
- **Discord Community Access**
  - "Join Discord" card with purple gradient design
  - Prominently displayed on dashboard sidebar
  - Link to Zorro trading community
  - Peer discussions and support
  - External link indicator
  
- **Email Delivery Status**
  - Display current status (Active/Paused)
  - Show delivery time (8:00 AM EST)
  - Quick status indicator with green badge

---

### 3. Daily AI Report Generation

#### 3.1 Report Content (from TradingAgents)
- **Executive Summary** (30 seconds)
  - Clear recommendation
  - Top 3 factors
  - Risk level
  
- **AI Analysis Sections**
  - Fundamental Analysis
  - Technical Analysis  
  - Sentiment Analysis
  - Risk Assessment
  
- **Action Items**
  - Entry/exit points
  - Position sizing
  - Key levels to watch

#### 3.2 Generation Schedule (Weekdays Only)
- **Monday-Friday Only**: No weekend reports
- **5 AM EST**: Trigger TradingAgents analysis
- **7:30 AM EST**: Format reports
- **8:00 AM EST**: Send emails to all users
- **Dashboard Update**: Available by 8 AM EST

---

### 4. Email Delivery System

#### 4.1 Daily Report Email (Weekdays, 8 AM EST)
- **Mobile-Responsive Template**
  - Executive summary at top
  - Clear BUY/HOLD/SELL recommendation
  - Link to full report on dashboard
  - Key charts and metrics
  - Financial disclaimer (not investment advice)
  - Discord community link
  - Unsubscribe link

#### 4.2 System Emails
- **Welcome Email**: 
  - Sent immediately after signup
  - Discord invite link included
  - First report timing explanation
- **Verification Email**: For email signups only
- **Daily Reports**: Weekdays at 8 AM EST
- **Friday Recap**: Week's performance summary

---

## Technical Implementation

### Supabase Architecture
- **Authentication**: Supabase Auth (Google OAuth + Email)
- **Database**: PostgreSQL via Supabase
- **Real-time**: Supabase subscriptions for live updates
- **Storage**: Supabase Storage for report assets
- **Row Level Security**: User data isolation

### API Endpoints (FastAPI - Backend Only)
```
# Report Generation (Cron Jobs)
POST /api/reports/generate  - Generate shared reports for all unique symbols
GET  /api/reports/needed    - Get list of unique symbols to generate

# User Management
PUT  /api/user/stock        - Change user's stock symbol
PUT  /api/user/persona      - Update persona type
GET  /api/user/subscription - Get user's current subscription

# Stock Validation
POST /api/stocks/validate   - Validate ticker symbol
GET  /api/stocks/popular    - Get popular stocks list

# Email Service (Cron Job)
POST /api/email/send-daily  - Send daily reports to all subscribers
```

### Database Tables (Supabase)
```sql
-- Managed by Supabase Auth
auth.users (id, email, provider, created_at)

-- Custom tables
profiles (
  id UUID PRIMARY KEY REFERENCES auth.users,
  persona_type TEXT,
  created_at TIMESTAMP
)

subscriptions (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES auth.users,
  stock_symbol TEXT NOT NULL,
  is_paused BOOLEAN DEFAULT false,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
)

reports (
  id UUID PRIMARY KEY,
  stock_symbol TEXT NOT NULL,
  date DATE NOT NULL,
  recommendation TEXT CHECK (recommendation IN ('BUY', 'HOLD', 'SELL')),
  content JSONB NOT NULL,
  generated_at TIMESTAMP,
  UNIQUE(stock_symbol, date)  -- One report per stock per day
)

user_reports (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES auth.users,
  report_id UUID REFERENCES reports,
  delivered_at TIMESTAMP,
  opened_at TIMESTAMP
)
```

### Report Generation Strategy (MVP)
```
Daily Workflow (5 AM EST):
1. Query: SELECT DISTINCT stock_symbol FROM subscriptions WHERE NOT is_paused
2. For each unique symbol:
   - Check if report exists for today
   - If not, generate ONE report using TradingAgents
   - Store in reports table
3. At 8 AM EST:
   - Send emails to all subscribers
   - Each email links to the SAME report for that stock

Example: 100 users want AAPL = 1 report generated, 100 emails sent
```

### Integration Points
- **Supabase**: Complete auth, database, real-time, and storage solution
- **TradingAgents**: AI analysis generation (existing system)
- **Yahoo Finance**: Stock validation
- **SendGrid/Resend**: Email delivery (8 AM EST)
- **Intercom**: Customer support chat widget
- **Discord API**: Community invites and engagement

---

## MVP Scope (Phase 1)

### Must Have
1. Google OAuth + email registration
2. Persona identification question
3. Dashboard with current report
4. Stock symbol selection
5. Daily email delivery (8 AM EST, weekdays)
6. Report archive viewing
7. Intercom support chat
8. Discord community integration

### Fixed for MVP (No Configuration)
- Delivery time: 8 AM EST
- Report complexity: Intermediate
- Email frequency: Weekdays only

### Nice to Have (Phase 2)
1. Personalized content based on persona
2. Multiple complexity levels
3. PDF report downloads
4. Advanced search and filters
5. Pro features implementation:
   - Brokerage account integration
   - Multiple stock tracking
   - Portfolio performance dashboard
   - Personalized recommendations

### Not Included (Future)
1. Landing page
2. Marketing site
3. Payment processing (Beta is free interest collection only)
4. Social features beyond Discord

---

## Future Personalization (Post-MVP)

Based on collected persona data, future versions will:

### For "Overwhelmed Beginners"
- Simplified language in reports
- Educational tooltips and glossary
- Lower email frequency option
- "Learn as you go" features

### For "Cautious Mid-Career Savers"
- Risk-focused analysis
- Long-term performance emphasis
- Conservative recommendations highlighted
- Retirement planning context

### For "Experienced DIY Investors"
- Technical analysis details
- Advanced metrics and indicators
- API access for integration
- Multiple stock tracking

### For "Ambitious Young Professionals"
- Quick-read summaries
- Mobile-optimized experience
- Growth stock focus
- Push notifications for opportunities

---

## Success Metrics

### Core Metrics
- Daily active users > 20%
- Email open rate > 40%
- Report engagement > 2 minutes
- 30-day retention > 60%

### Persona Metrics (Track for Future)
- Distribution of user personas
- Engagement by persona type
- Retention by persona type
- Feature usage by persona

### Quality Metrics
- Report generation success > 99%
- Email delivery rate > 98%
- Dashboard load time < 2 seconds