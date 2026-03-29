# Zorro Frontend - Project Instructions for Claude

## Project Overview
Zorro is an AI-powered trading workflow platform that enables developers to deploy trading agents in minutes. This is the frontend application built with Next.js 15, React 19, and TypeScript.

## Tech Stack
- **Framework**: Next.js 15.4.6 with Turbopack
- **UI Library**: React 19 with TypeScript
- **Styling**: Tailwind CSS with custom Zorro theme
- **Authentication**: Supabase
- **Theme**: Dark/Light mode with automatic time-based defaults

## Project Structure
```
frontend/
├── app/                    # Next.js app directory
│   ├── auth/              # Authentication pages
│   ├── dashboard/         # User dashboard
│   ├── onboarding/        # User onboarding flow
│   ├── protected/         # Protected routes
│   ├── layout.tsx         # Root layout with theme
│   └── page.tsx           # Landing page
├── components/            # React components
│   ├── ui/               # Reusable UI components
│   ├── auth/             # Auth-related components
│   ├── onboarding/       # Onboarding components
│   └── stocks/           # Stock-related components
├── lib/                   # Utilities and configs
│   └── supabase/         # Supabase client setup
└── public/               # Static assets
```

## Design System

### Colors
```css
--zorro-green: #00C805    /* Primary brand color */
--zorro-dark: #121212     /* Dark backgrounds */
--zorro-light: #F5F5F5    /* Light backgrounds */
```

### Typography
- **Display Font**: Space Grotesk (headings, branding)
- **Body Font**: Inter (content, UI elements)

### Component Patterns
- Use `/components/ui/` components as base building blocks
- Follow existing patterns in `Button`, `Card`, `Input` components
- Maintain dark/light theme compatibility using Tailwind's `dark:` prefix

## Development Commands
```bash
npm run dev       # Start development server with Turbopack
npm run build     # Build for production
npm run start     # Start production server
npm run lint      # Run ESLint
```

## Key Features

### 1. Theme System
- Automatic dark mode between 7pm-7am
- Manual toggle via ThemeToggle component
- Persisted in localStorage as 'zorro-theme'
- No flash on page load (inline script in layout)

### 2. Authentication Flow
- Supabase-based authentication
- Protected routes in `/app/protected/`
- Auth components in `/components/auth/`
- Middleware for route protection

### 3. Landing Page
- Marketing content with features, pricing, how-it-works
- Signup form with early access waitlist
- Responsive design with mobile-first approach
- Animated workflow diagrams

## Environment Variables
Required in `.env` or `.env.local`:
```
NEXT_PUBLIC_SUPABASE_URL=your-project-url
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_OR_ANON_KEY=your-anon-key
```

## Code Style Guidelines

### Component Structure
```tsx
// Use functional components with TypeScript
export default function ComponentName() {
  // Component logic
  return (
    // JSX with Tailwind classes
  )
}
```

### Styling Approach
1. Use Tailwind utility classes primarily
2. Custom CSS only when necessary in `globals.css`
3. Maintain dark mode support with `dark:` variants
4. Use CSS variables for theme colors

### State Management
- Use React hooks for local state
- Supabase for authentication state
- Consider React Context for global app state

## Common Tasks

### Adding a New Page
1. Create new file in `app/` directory
2. Export default component as `Page`
3. Add authentication if needed via middleware

### Creating a Component
1. Add to appropriate folder in `components/`
2. Use TypeScript interfaces for props
3. Include dark mode variants
4. Export from index file if creating a module

### Modifying Theme
1. Update CSS variables in `globals.css`
2. Modify Tailwind config if needed
3. Test both light and dark modes

## Testing Approach
- Manual testing via development server
- Ensure responsive design works
- Test dark/light theme transitions
- Verify Supabase authentication flows

## Performance Considerations
- Use Next.js Image component for images
- Implement lazy loading for heavy components
- Utilize Turbopack for fast development builds
- Keep bundle size minimal

## Deployment
- Optimized for Vercel deployment
- Environment variables needed in production
- Ensure Supabase project is configured

## Legal & Compliance
- Trading platform disclaimer required
- "Not financial advice" notices
- Terms of Use and Privacy Policy pages needed

## AI Agent Integration
This frontend will connect to the Zorro backend API for:
- Trading workflow execution
- Multi-agent orchestration
- Historical backtesting
- Real-time monitoring

## Important Notes
1. Always maintain the professional financial services aesthetic
2. Ensure accessibility standards are met
3. Keep performance metrics in mind (sub-3s load times)
4. Follow existing code patterns for consistency
5. Test on multiple screen sizes and browsers

## Quick Start for New Sessions
1. Run `npm install` if dependencies not installed
2. Start dev server: `npm run dev`
3. Access at `http://localhost:3000`
4. Check `.env` for required variables
5. Review recent changes in git history