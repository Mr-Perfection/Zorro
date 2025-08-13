import { createClient } from "@/lib/supabase/server";

/**
 * Admin emails that have access to admin features
 * In production, consider storing these in a database or environment variable
 */
const ADMIN_EMAILS = [
  'stephen@zorrohq.com',
  'admin@zorrohq.com',
];

/**
 * Check if the current user is an admin
 * Checks multiple sources:
 * 1. User metadata (is_admin flag)
 * 2. App metadata (role field)
 * 3. Email whitelist
 */
export async function isUserAdmin(): Promise<boolean> {
  try {
    const supabase = await createClient();
    const { data, error } = await supabase.auth.getUser();
    
    if (error || !data?.user) {
      return false;
    }

    const user = data.user;

    // Check 1: User metadata is_admin flag
    if (user.user_metadata?.is_admin === true) {
      return true;
    }

    // Check 2: User metadata role
    if (user.user_metadata?.role === 'admin' || user.user_metadata?.role === 'owner') {
      return true;
    }

    // Check 3: App metadata is_admin flag
    if (user.app_metadata?.is_admin === true) {
      return true;
    }

    // Check 4: App metadata role
    if (user.app_metadata?.role === 'admin' || user.app_metadata?.role === 'owner') {
      return true;
    }

    // Check 5: Email whitelist
    if (user.email && ADMIN_EMAILS.includes(user.email)) {
      return true;
    }

    // Check 6: Domain-based (all @zorrohq.com emails)
    // Uncomment if you want all zorrohq.com emails to have admin access
    // if (user.email?.endsWith('@zorrohq.com')) {
    //   return true;
    // }

    return false;
  } catch (error) {
    console.error('Error checking admin status:', error);
    return false;
  }
}

/**
 * Get current user's admin status and details
 * Useful for debugging and displaying admin info
 */
export async function getAdminStatus(): Promise<{
  isAdmin: boolean;
  email?: string;
  reason?: string;
}> {
  try {
    const supabase = await createClient();
    const { data, error } = await supabase.auth.getUser();
    
    if (error || !data?.user) {
      return { isAdmin: false, reason: 'Not authenticated' };
    }

    const user = data.user;

    // Check various admin indicators and return the reason
    if (user.user_metadata?.is_admin === true) {
      return { isAdmin: true, email: user.email, reason: 'User metadata is_admin flag' };
    }

    if (user.user_metadata?.role === 'admin' || user.user_metadata?.role === 'owner') {
      return { isAdmin: true, email: user.email, reason: `User metadata role: ${user.user_metadata.role}` };
    }

    if (user.app_metadata?.is_admin === true) {
      return { isAdmin: true, email: user.email, reason: 'App metadata is_admin flag' };
    }

    if (user.app_metadata?.role === 'admin' || user.app_metadata?.role === 'owner') {
      return { isAdmin: true, email: user.email, reason: `App metadata role: ${user.app_metadata.role}` };
    }

    if (user.email && ADMIN_EMAILS.includes(user.email)) {
      return { isAdmin: true, email: user.email, reason: 'Email in admin whitelist' };
    }

    return { isAdmin: false, email: user.email, reason: 'No admin privileges' };
  } catch (error) {
    console.error('Error getting admin status:', error);
    return { isAdmin: false, reason: 'Error checking status' };
  }
}

/**
 * Require admin access for a server component
 * Redirects to login or shows unauthorized if not admin
 */
export async function requireAdmin() {
  const isAdmin = await isUserAdmin();
  
  if (!isAdmin) {
    // You can redirect or throw an error here
    throw new Error('Unauthorized: Admin access required');
  }
  
  return true;
}