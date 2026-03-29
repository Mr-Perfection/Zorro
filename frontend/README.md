## Prerequisites

Before deploying, ensure you have:

1. **Required Tools:**
   ```bash
   # Install Supabase CLI
   brew install supabase/tap/supabase
   
   # Install Vercel CLI
   npm install -g vercel
   ```

2. **Accounts:**
   - [Supabase account](https://supabase.com) (free tier available)
   - [Vercel account](https://vercel.com) (free tier available)
   - Domain registrar access (for custom domain)

## Waitlist Feature

### Local Development Setup

1. **Install Supabase CLI**:
   ```bash
   # macOS
   brew install supabase/tap/supabase
   
   # Other platforms: see https://supabase.com/docs/guides/cli
   ```

2. **Start Supabase locally**:
   ```bash
   supabase login
   supabase start
   ```
   
   This will output your local credentials:
   ```
   API URL: http://127.0.0.1:54321
   Service Role Key: eyJ...  # Use this for SUPABASE_SERVICE_ROLE_KEY
   ```

3. **Apply the migration**:
   ```bash
   # Apply all migrations
   supabase db reset
   
   # Or apply specific migration
   supabase db push
   ```

4. **Set environment variables** in `.env.local`:
   ```
   NEXT_PUBLIC_SUPABASE_URL=http://127.0.0.1:54321
   SUPABASE_SERVICE_ROLE_KEY=<service-role-key-from-supabase-start>
   ```

5. **Start the development server**:
   ```bash
   npm run dev
   ```

6. **Test the waitlist endpoint**:
   ```bash
   # Test successful submission
   curl -X POST http://localhost:3000/api/waitlist \
     -H "Content-Type: application/json" \
     -d '{
       "email": "test@example.com",
       "consent": true,
       "persona": "engineer",
       "use_case": "Building trading bots"
     }'
   ```

## 🚀 Quick Deploy (One Command)

For the fastest deployment, use our automated script:

```bash
./scripts/deploy-production.sh
```

This script will:
1. Set up your Supabase project and run migrations
2. Configure environment variables
3. Deploy to Vercel
4. Set up production environment variables
5. Verify the deployment

## Deployment Scripts

We provide automated deployment scripts in the `/scripts` directory:

| Script | Purpose |
|--------|---------|
| `deploy-production.sh` | Complete production deployment (recommended) |
| `setup-env.sh` | Interactive environment variable setup |
| `deploy-supabase.sh` | Deploy database migrations to Supabase |
| `deploy-vercel.sh` | Deploy application to Vercel |

### Using the Scripts

1. **First-time setup:**
   ```bash
   # Make scripts executable
   chmod +x scripts/*.sh
   
   # Run complete deployment
   ./scripts/deploy-production.sh
   ```

2. **Update existing deployment:**
   ```bash
   # Just deploy code changes
   vercel --prod
   
   # Update database migrations
   ./scripts/deploy-supabase.sh [PROJECT-REF]
   
   # Update environment variables
   ./scripts/setup-env.sh
   ./scripts/deploy-vercel.sh
   ```

### Manual Production Deployment (Vercel + Supabase Cloud)

1. **Create Supabase Cloud Project**:
   - Go to [Supabase Dashboard](https://supabase.com/dashboard)
   - Create a new project
   - Wait for project to initialize

2. **Run Migrations**:
   ```bash
   # Using CLI (recommended)
   supabase link --project-ref [YOUR-PROJECT-REF]
   supabase db push
   
   # Or manually in SQL Editor:
   # Copy contents of supabase/migrations/20250113000000_create_waitlist.sql
   ```

3. **Set Up Admin Authentication**:
   - Admin access is granted to users with:
     - Email `stephen@zorrohq.com` (hardcoded in `/lib/auth/admin.ts`)
     - Any user with `is_admin: true` in user metadata
     - Any user with `role: 'admin'` or `role: 'owner'` in metadata
   - To add more admin emails, edit the `ADMIN_EMAILS` array in `/lib/auth/admin.ts`
   - Visit `/admin/debug` when logged in to see your auth status

4. **Configure Vercel Environment Variables**:
   - Go to your Vercel project settings → Environment Variables
   - Add the following:
     ```
     NEXT_PUBLIC_SUPABASE_URL=https://<PROJECT_REF>.supabase.co
     NEXT_PUBLIC_SUPABASE_PUBLISHABLE_OR_ANON_KEY=<your-anon-key>
     SUPABASE_SERVICE_ROLE_KEY=<your-service-role-key>
     NEXT_PUBLIC_ENVIRONMENT=production
     ```
   - Get these values from Supabase Dashboard → Settings → API

5. **Add Custom Domain (zorrohq.com)**:
   - In Vercel Dashboard → Settings → Domains
   - Add `zorrohq.com` and `www.zorrohq.com`
   - Configure DNS records as instructed by Vercel

6. **Deploy to Vercel**:
   ```bash
   vercel --prod
   ```

7. **Verify Production Endpoints**:
   ```bash
   # Test waitlist submission
   curl -X POST https://zorrohq.com/api/waitlist \
     -H "Content-Type: application/json" \
     -d '{
       "email": "production@test.com",
       "consent": true,
       "persona": "trader",
       "use_case": "Automated trading strategies"
     }'
   
   # Admin dashboard (requires login)
   # Visit https://zorrohq.com/admin/waitlist
   # Login with stephen@zorrohq.com to access admin features
   ```

### Environment Variables for Waitlist

The waitlist feature requires an additional environment variable:

```
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

This key is used server-side only for secure database insertions. Never expose it to the client.

### Testing the Waitlist API

Comprehensive test examples with curl:

```bash
# 1. Test successful submission
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "consent": true,
    "persona": "engineer",
    "use_case": "Building trading bots",
    "utm_source": "direct"
  }'
# Expected: HTTP 200, {"ok": true, "message": "Welcome to the waitlist!..."}

# 2. Test duplicate email (should handle gracefully)
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "consent": true,
    "persona": "trader",
    "use_case": "Different use case"
  }'
# Expected: HTTP 200, {"ok": true, "message": "Thank you for your interest!..."}

# 3. Test missing consent (should fail)
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{
    "email": "noconsent@example.com",
    "consent": false,
    "persona": "engineer",
    "use_case": "Testing"
  }'
# Expected: HTTP 400, {"ok": false, "error": "EMAIL_AND_CONSENT_REQUIRED", ...}

# 4. Test honeypot field (spam detection)
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{
    "email": "spam@example.com",
    "consent": true,
    "persona": "trader",
    "use_case": "Testing",
    "company": "SpamCo"
  }'
# Expected: HTTP 400, {"ok": false, "error": "SPAM_DETECTED", ...}

# 5. Test invalid email format
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{
    "email": "not-an-email",
    "consent": true,
    "persona": "engineer",
    "use_case": "Testing"
  }'
# Expected: HTTP 400, {"ok": false, "error": "INVALID_REQUEST", ...}

# 6. Test with UTM parameters
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{
    "email": "marketing@example.com",
    "consent": true,
    "persona": "startup_founder",
    "use_case": "Launch trading platform",
    "utm_source": "twitter",
    "utm_medium": "social",
    "utm_campaign": "launch_week"
  }'
# Expected: HTTP 200, with UTM params stored in database
```

### Vercel Deployment

When deploying to Vercel, add the required environment variables:

1. Go to your Vercel project settings
2. Navigate to Environment Variables
3. Add the following:
   - `SUPABASE_SERVICE_ROLE_KEY` - Your Supabase service role key
   - `NEXT_PUBLIC_ADMIN_TOKEN` - A secure token for admin dashboard access
   - `NEXT_PUBLIC_GA_ID` (optional) - Google Analytics ID
   - `NEXT_PUBLIC_PLAUSIBLE_DOMAIN` (optional) - Plausible Analytics domain
4. Redeploy your application

## Admin Dashboard

### Admin Routes
- `/admin/waitlist` - View and manage waitlist submissions
- `/admin/debug` - Debug authentication and user metadata (development)

### Admin Authentication
The admin system uses Supabase authentication with multiple authorization checks:

1. **User Metadata**: Checks for `is_admin: true` or `role: 'admin'/'owner'` in user/app metadata
2. **Email Whitelist**: Hardcoded list in `/lib/auth/admin.ts` (includes `stephen@zorrohq.com`)
3. **Automatic Protection**: All `/admin/*` routes require authentication and admin privileges

### Admin Features
- View all waitlist submissions with filtering and search
- Export waitlist data to CSV
- View submission statistics by persona
- Debug authentication status and metadata

### Adding New Admins
To grant admin access to additional users:

1. **Option 1**: Add email to `ADMIN_EMAILS` array in `/lib/auth/admin.ts`
2. **Option 2**: Set user metadata in Supabase:
   ```sql
   UPDATE auth.users 
   SET raw_user_meta_data = jsonb_set(raw_user_meta_data, '{is_admin}', 'true')
   WHERE email = 'new-admin@example.com';
   ```

## Optional Features (Future Implementation)

### hCaptcha Integration
To add hCaptcha for bot protection:
1. Sign up at https://hcaptcha.com
2. Add environment variables:
   ```
   NEXT_PUBLIC_HCAPTCHA_SITE_KEY=your-site-key
   HCAPTCHA_SECRET_KEY=your-secret-key
   ```
3. Install `@hcaptcha/react-hcaptcha` package
4. Add verification to `/api/waitlist` endpoint

### Upstash Rate Limiting
For production-grade rate limiting:
1. Create Upstash Redis database at https://upstash.com
2. Add environment variables:
   ```
   UPSTASH_REDIS_REST_URL=your-redis-url
   UPSTASH_REDIS_REST_TOKEN=your-redis-token
   ```
3. Install `@upstash/ratelimit` package
4. Replace in-memory rate limiting in `/api/waitlist`

### Resend Email Integration (Double Opt-in)
For email confirmation:
1. Sign up at https://resend.com
2. Add environment variable:
   ```
   RESEND_API_KEY=your-api-key
   ```
3. Install `resend` package
4. Add confirmation email workflow to `/api/waitlist`
5. Update migration to track `confirmed_at` timestamp

## Analytics Integration

The waitlist form includes analytics tracking for:
- Form submissions (successful and failed)
- Modal open/close events
- Form validation errors
- UTM parameter tracking

Supported analytics providers:
- Google Analytics 4
- Plausible Analytics
- PostHog

To enable analytics, add the appropriate tracking scripts to your site and configure the environment variables.

## Deploy to Vercel

Vercel deployment will guide you through creating a Supabase account and project.

After installation of the Supabase integration, all relevant environment variables will be assigned to the project so the deployment is fully functioning.

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fvercel%2Fnext.js%2Ftree%2Fcanary%2Fexamples%2Fwith-supabase&project-name=nextjs-with-supabase&repository-name=nextjs-with-supabase&demo-title=nextjs-with-supabase&demo-description=This+starter+configures+Supabase+Auth+to+use+cookies%2C+making+the+user%27s+session+available+throughout+the+entire+Next.js+app+-+Client+Components%2C+Server+Components%2C+Route+Handlers%2C+Server+Actions+and+Middleware.&demo-url=https%3A%2F%2Fdemo-nextjs-with-supabase.vercel.app%2F&external-id=https%3A%2F%2Fgithub.com%2Fvercel%2Fnext.js%2Ftree%2Fcanary%2Fexamples%2Fwith-supabase&demo-image=https%3A%2F%2Fdemo-nextjs-with-supabase.vercel.app%2Fopengraph-image.png)

The above will also clone the Starter kit to your GitHub, you can clone that locally and develop locally.

If you wish to just develop locally and not deploy to Vercel, [follow the steps below](#clone-and-run-locally).

## Clone and run locally

1. You'll first need a Supabase project which can be made [via the Supabase dashboard](https://database.new)

2. Create a Next.js app using the Supabase Starter template npx command

   ```bash
   npx create-next-app --example with-supabase with-supabase-app
   ```

   ```bash
   yarn create next-app --example with-supabase with-supabase-app
   ```

   ```bash
   pnpm create next-app --example with-supabase with-supabase-app
   ```

3. Use `cd` to change into the app's directory

   ```bash
   cd with-supabase-app
   ```

4. Rename `.env.example` to `.env.local` and update the following:

   ```
   NEXT_PUBLIC_SUPABASE_URL=[INSERT SUPABASE PROJECT URL]
   NEXT_PUBLIC_SUPABASE_ANON_KEY=[INSERT SUPABASE PROJECT API ANON KEY]
   SUPABASE_SERVICE_ROLE_KEY=[INSERT SUPABASE SERVICE ROLE KEY]
   ```

   Both `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` can be found in [your Supabase project's API settings](https://supabase.com/dashboard/project/_?showConnect=true)
   
   The `SUPABASE_SERVICE_ROLE_KEY` is also found in the same API settings page under "Service Role Key". **Keep this key secret and never expose it to the client.**

5. You can now run the Next.js local development server:

   ```bash
   npm run dev
   ```

   The starter kit should now be running on [localhost:3000](http://localhost:3000/).

6. This template comes with the default shadcn/ui style initialized. If you instead want other ui.shadcn styles, delete `components.json` and [re-install shadcn/ui](https://ui.shadcn.com/docs/installation/next)

> Check out [the docs for Local Development](https://supabase.com/docs/guides/getting-started/local-development) to also run Supabase locally.

## Feedback and issues

Please file feedback and issues over on the [Supabase GitHub org](https://github.com/supabase/supabase/issues/new/choose).

## Troubleshooting

### Common Issues

**Waitlist API returns 307 redirect:**
- The middleware is redirecting unauthenticated requests
- Solution: Already fixed - `/api/waitlist` is excluded from auth

**Admin access denied:**
- Visit `/admin/debug` to see your auth details
- Check that your email is `stephen@zorrohq.com` or in the admin list
- Verify you're logged in with the correct account

**Supabase connection errors:**
- Verify all environment variables are set correctly
- Check that your Supabase project is active (not paused)
- Ensure the service role key is correct

**Vercel deployment fails:**
- Check that all environment variables are set
- Verify Node.js version compatibility (18.x or higher)
- Check build logs at: https://vercel.com/[account]/[project]/functions

**Migration errors:**
- Ensure you're linked to the correct project: `supabase projects list`
- Check migration status: `supabase migration list --linked`
- Try manual migration in SQL Editor if CLI fails

### Quick Commands Reference

```bash
# Check deployment status
vercel ls

# View logs
vercel logs

# List environment variables
vercel env ls

# Check Supabase status
supabase status

# View migration diff
supabase db diff

# Rollback deployment
vercel rollback

# Add custom domain
vercel domains add zorrohq.com
```

## More Supabase examples

- [Next.js Subscription Payments Starter](https://github.com/vercel/nextjs-subscription-payments)
- [Cookie-based Auth and the Next.js 13 App Router (free course)](https://youtube.com/playlist?list=PL5S4mPUpp4OtMhpnp93EFSo42iQ40XjbF)
- [Supabase Auth and the Next.js App Router](https://github.com/supabase/supabase/tree/master/examples/auth/nextjs)
