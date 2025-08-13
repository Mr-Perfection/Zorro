## Waitlist Feature Setup

### Database Migration

Before starting the app, you need to run the waitlist migration to create the necessary database table:

1. Go to your [Supabase Dashboard](https://supabase.com/dashboard)
2. Select your project
3. Navigate to the SQL Editor
4. Open and run the migration file: `supabase/migrations/20250113000000_create_waitlist.sql`

This creates a secure `waitlist_submissions` table with Row Level Security enabled.

### Environment Variables for Waitlist

The waitlist feature requires an additional environment variable:

```
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

This key is used server-side only for secure database insertions. Never expose it to the client.

### Testing the Waitlist API

You can test the waitlist endpoint with curl:

```bash
# Test successful submission
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "consent": true,
    "persona": "engineer",
    "use_case": "Building trading bots",
    "utm_source": "direct"
  }'

# Test validation (missing consent)
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "consent": false}'
```

### Vercel Deployment

When deploying to Vercel, add the required environment variables:

1. Go to your Vercel project settings
2. Navigate to Environment Variables
3. Add the following:
   - `SUPABASE_SERVICE_ROLE_KEY` - Your Supabase service role key
   - `ADMIN_TOKEN` - A secure token for admin dashboard access
   - `NEXT_PUBLIC_GA_ID` (optional) - Google Analytics ID
   - `NEXT_PUBLIC_PLAUSIBLE_DOMAIN` (optional) - Plausible Analytics domain
4. Redeploy your application

## Admin Dashboard

Access the waitlist admin dashboard at `/admin/waitlist` to:
- View all waitlist submissions
- Filter by persona or search by email
- Export data to CSV
- View submission statistics

**Security Note**: The admin dashboard requires authentication. In production, implement proper role-based access control.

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

## More Supabase examples

- [Next.js Subscription Payments Starter](https://github.com/vercel/nextjs-subscription-payments)
- [Cookie-based Auth and the Next.js 13 App Router (free course)](https://youtube.com/playlist?list=PL5S4mPUpp4OtMhpnp93EFSo42iQ40XjbF)
- [Supabase Auth and the Next.js App Router](https://github.com/supabase/supabase/tree/master/examples/auth/nextjs)
