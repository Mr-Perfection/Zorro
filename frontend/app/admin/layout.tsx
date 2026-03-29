import { redirect } from "next/navigation";
import Link from "next/link";
import { isUserAdmin, getAdminStatus } from "@/lib/auth/admin";
import { createClient } from "@/lib/supabase/server";

export default async function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  // Check if user is authenticated
  const supabase = await createClient();
  const { data: { user }, error } = await supabase.auth.getUser();
  
  if (error || !user) {
    // Not authenticated, redirect to login
    redirect("/auth/login");
  }

  // Check if user is admin
  const isAdmin = await isUserAdmin();
  const adminStatus = await getAdminStatus();
  
  if (!isAdmin) {
    // Authenticated but not admin - show unauthorized page
    return (
      <div className="min-h-screen bg-white dark:bg-zinc-950 flex items-center justify-center p-8">
        <div className="max-w-md w-full text-center">
          <div className="bg-red-50 dark:bg-red-950 border border-red-200 dark:border-red-800 rounded-lg p-8">
            <h1 className="text-2xl font-bold text-red-900 dark:text-red-100 mb-4">
              Access Denied
            </h1>
            <p className="text-red-700 dark:text-red-300 mb-2">
              You don&apos;t have permission to access this admin area.
            </p>
            <p className="text-sm text-red-600 dark:text-red-400 mb-6">
              Logged in as: {user.email}
            </p>
            <div className="space-y-3">
              <Link
                href="/dashboard"
                className="block w-full bg-zinc-900 dark:bg-zinc-100 text-white dark:text-black px-4 py-2 rounded-lg hover:opacity-90 transition-opacity"
              >
                Go to Dashboard
              </Link>
              <Link
                href="/"
                className="block w-full border border-zinc-300 dark:border-zinc-700 px-4 py-2 rounded-lg hover:bg-zinc-50 dark:hover:bg-zinc-900 transition-colors"
              >
                Back to Home
              </Link>
            </div>
          </div>
          
          {/* Debug info in development */}
          {process.env.NODE_ENV === 'development' && (
            <div className="mt-4 p-4 bg-zinc-100 dark:bg-zinc-900 rounded-lg text-left">
              <p className="text-xs font-mono text-zinc-600 dark:text-zinc-400">
                Debug: {adminStatus.reason}
              </p>
            </div>
          )}
        </div>
      </div>
    );
  }

  // User is authenticated and is admin - show admin layout
  return (
    <div className="min-h-screen bg-white dark:bg-zinc-950">
      {/* Admin Navigation Bar */}
      <nav className="border-b border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center space-x-8">
              <div className="flex-shrink-0 flex items-center">
                <span className="text-xl font-bold text-[var(--zorro-green)]">
                  Zorro Admin
                </span>
              </div>
              <div className="flex space-x-4">
                <Link
                  href="/admin/waitlist"
                  className="text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-100 px-3 py-2 rounded-md text-sm font-medium"
                >
                  Waitlist
                </Link>
                <Link
                  href="/admin/debug"
                  className="text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-100 px-3 py-2 rounded-md text-sm font-medium"
                >
                  Debug
                </Link>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-zinc-600 dark:text-zinc-400">
                {user.email}
              </span>
              <Link
                href="/dashboard"
                className="text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-100 text-sm"
              >
                Exit Admin
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Admin Content */}
      <main>{children}</main>
    </div>
  );
}