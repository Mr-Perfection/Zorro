# User Flows - Zorro Daily

## Overview
User journey maps for the Zorro Daily MVP, focusing on simplified onboarding and daily engagement with AI-powered stock insights.

---

## 1. New User Registration Flow

### Path A: Google OAuth (Recommended)
```
START → Sign Up Page
    ↓
Click "Continue with Google"
    ↓
Google OAuth Consent
    ↓
Account Created → Onboarding Step 1
    ↓
"Which best describes your investing experience?" (Persona Question)
    ↓
Select Answer → Onboarding Step 2
    ↓
"Which stock would you like to follow?" (Stock Selection)
    ↓
Search/Select Ticker → Validate
    ↓
Onboarding Step 3: "Join our Discord Community!"
    ↓
Show Discord Invite (Can skip or join)
    ↓
Dashboard Access → Show Intercom Widget
    ↓
Welcome Email Sent (with Discord link)
    ↓
END → User on Dashboard
```

### Path B: Email Registration
```
START → Sign Up Page
    ↓
Enter Email + Password
    ↓
Click "Create Account"
    ↓
Verification Email Sent
    ↓
User Checks Email → Clicks Verify Link
    ↓
Account Verified → Onboarding Step 1
    ↓
[Continue same as Google OAuth from Persona Question...]
```

### Error Scenarios
- **Invalid Email**: Show inline error, stay on page
- **Weak Password**: Show requirements, stay on page
- **Email Already Exists**: Suggest login or password reset
- **Stock Symbol Invalid**: Show error, suggest alternatives
- **Network Error**: Show retry option

---

## 2. Daily Report Consumption Flow

### Morning Email Journey
```
8:00 AM EST → Email Received
    ↓
User Opens Email on Mobile
    ↓
Sees Executive Summary
    - BUY/HOLD/SELL recommendation
    - Top 3 factors
    - Key metrics
    ↓
Clicks "View Full Report"
    ↓
Opens Dashboard (auto-login if needed)
    ↓
Today's Report Section Displayed
    ↓
User Actions:
    - Read full analysis
    - Check risk assessment
    - View entry/exit points
    - Share to Discord
    ↓
Optional: Click Intercom for questions
    ↓
END → Informed trading decision
```

### Dashboard Direct Access
```
User Bookmarks Dashboard
    ↓
Direct Dashboard Visit
    ↓
Auto-login (if cookie present)
    ↓
Today's Report Featured
    ↓
[Continue same as email flow...]
```

---

## 3. Stock Symbol Change Flow

### Change Tracked Stock
```
START → User on Dashboard
    ↓
Click Settings Icon or "Change Stock" button
    ↓
Settings Page → Stock Management Section
    ↓
Current Stock Displayed: "Following: NVDA"
    ↓
Click "Change Stock"
    ↓
Search Modal Opens
    ↓
Type New Symbol (e.g., "AAPL")
    ↓
Autocomplete Suggestions
    ↓
Select "AAPL - Apple Inc."
    ↓
Validation Check (Yahoo Finance API)
    ↓
If Valid:
    - Show confirmation: "You'll receive AAPL analysis starting tomorrow"
    - Update subscription
    - Return to dashboard
    ↓
If Invalid:
    - Show error: "Symbol not found"
    - Suggest alternatives
    - Stay in modal
    ↓
END → Stock Updated
```

### Limitations
- Maximum 3 changes per week (prevent abuse)
- Changes take effect next trading day
- History of previous stocks saved

---

## 4. Support Interaction Flow

### Intercom Chat Support
```
User Has Question
    ↓
Sees Intercom Widget (bottom-right)
    ↓
Clicks Widget
    ↓
Chat Opens
    ↓
Automated Greeting:
"Hi! How can we help with your stock insights?"
    ↓
User Types Question
    ↓
Bot Attempts Answer
    ↓
If Unresolved:
    - Connect to human support
    - Estimated wait time shown
    ↓
Issue Resolved
    ↓
Chat Closed → Rating Request
```

### Discord Community Access
```
User Wants Community
    ↓
Multiple Entry Points:
    - Onboarding Step 3
    - Dashboard "Join Discord" button  
    - Welcome Email link
    - Daily Report footer
    ↓
Click Discord Invite
    ↓
Opens Discord (app or web)
    ↓
Join Zorro Community Server
    ↓
Channels Available:
    - #welcome
    - #daily-insights
    - #stock-discussion
    - #help-support
    ↓
Engage with Community
```

---

## 5. Returning User Flow

### Daily Login Pattern
```
Returning User
    ↓
Two Entry Points:
    1. Click link in daily email
    2. Direct dashboard visit
    ↓
Auto-login Check
    ↓
If Session Valid:
    - Direct to dashboard
    ↓
If Session Expired:
    - Show login page
    - Google or Email login
    ↓
Dashboard Displayed
    ↓
Today's Report Featured
    ↓
Check Report Archive
    ↓
Review Performance
```

---

## 6. Settings Management Flow

### Account Settings
```
Dashboard → Settings Icon
    ↓
Settings Page
    ↓
Three Sections:
    
1. Stock Management
   - Current stock
   - Change option
   - History
   
2. Email Preferences (MVP Fixed)
   - Show: "Daily reports at 8 AM EST"
   - Show: "Weekdays only"
   - Toggle: Pause/Resume emails
   
3. Account Settings
   - Email address (edit if not Google)
   - Password (if email user)
   - Delete account option
    ↓
Make Changes → Save
    ↓
Confirmation Message
    ↓
Return to Dashboard
```

---

## Key Design Decisions

### Simplified MVP Approach
- **No Landing Page**: Direct to auth/dashboard
- **Fixed Settings**: 8 AM EST, Intermediate level, Weekdays
- **Google OAuth Priority**: Reduces friction
- **Intercom Integration**: Immediate support
- **Discord Community**: Engagement and retention

### Friction Points Minimized
1. **Registration**: Google OAuth for 2-click signup
2. **Onboarding**: Only 3 steps, can skip Discord
3. **Daily Access**: One-click from email
4. **Support**: Visible Intercom widget
5. **Community**: Multiple Discord touchpoints

### Success Metrics
- Registration completion > 80%
- Onboarding completion > 90%
- Email click-through > 40%
- Dashboard return rate > 20% weekly
- Support interaction < 5% (low friction)

---

## Mobile Considerations

### Touch-Optimized Flows
- Large tap targets (44x44px minimum)
- Thumb-reachable CTAs
- Swipe gestures for report navigation
- Pull-to-refresh on dashboard

### Email Client Optimization
- Preview text shows recommendation
- Single-column layout
- Large CTA buttons
- Minimal images for fast load

### Progressive Web App
- Add to home screen prompt
- Offline report viewing
- Push notifications (future)