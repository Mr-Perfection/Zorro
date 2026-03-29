import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

export default async function AdminDebugPage() {
  const supabase = await createClient();

  // Get user data using both methods
  const { data: claimsData, error: claimsError } = await supabase.auth.getClaims();
  const { data: userData, error: userError } = await supabase.auth.getUser();
  
  if (claimsError || userError || !claimsData?.claims || !userData?.user) {
    redirect("/auth/login");
  }

  const user = userData.user;
  const claims = claimsData.claims;

  // Check potential admin indicators
  const potentialAdminChecks = {
    emailIsStephen: user.email === 'stephen@zorrohq.com',
    emailDomain: user.email?.endsWith('@zorrohq.com'),
    roleInClaims: claims.role,
    userMetadataRole: user.user_metadata?.role,
    userMetadataIsAdmin: user.user_metadata?.is_admin,
    appMetadataRole: user.app_metadata?.role,
    appMetadataIsAdmin: user.app_metadata?.is_admin,
    appMetadataProvider: user.app_metadata?.provider,
    createdAt: user.created_at,
  };

  return (
    <div className="min-h-screen bg-white dark:bg-zinc-950 p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Admin Auth Debug Page</h1>
        
        <div className="space-y-8">
          {/* User Email */}
          <div className="bg-zinc-100 dark:bg-zinc-900 p-4 rounded-lg">
            <h2 className="font-bold text-xl mb-2">Current User</h2>
            <p className="text-lg">{user.email}</p>
            <p className="text-sm text-zinc-600 dark:text-zinc-400">ID: {user.id}</p>
          </div>

          {/* Admin Check Results */}
          <div className="bg-zinc-100 dark:bg-zinc-900 p-4 rounded-lg">
            <h2 className="font-bold text-xl mb-4">Admin Status Checks</h2>
            <div className="space-y-2">
              {Object.entries(potentialAdminChecks).map(([key, value]) => (
                <div key={key} className="flex justify-between">
                  <span className="font-mono text-sm">{key}:</span>
                  <span className={`font-mono text-sm ${
                    value === true ? 'text-green-600' : 
                    value === false ? 'text-red-600' : 
                    'text-zinc-600 dark:text-zinc-400'
                  }`}>
                    {JSON.stringify(value)}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* JWT Claims */}
          <div className="bg-zinc-100 dark:bg-zinc-900 p-4 rounded-lg">
            <h2 className="font-bold text-xl mb-2">JWT Claims</h2>
            <pre className="text-xs font-mono overflow-auto max-h-96">
              {JSON.stringify(claims, null, 2)}
            </pre>
          </div>

          {/* User Object */}
          <div className="bg-zinc-100 dark:bg-zinc-900 p-4 rounded-lg">
            <h2 className="font-bold text-xl mb-2">Full User Object</h2>
            <pre className="text-xs font-mono overflow-auto max-h-96">
              {JSON.stringify(user, null, 2)}
            </pre>
          </div>

          {/* User Metadata */}
          <div className="bg-zinc-100 dark:bg-zinc-900 p-4 rounded-lg">
            <h2 className="font-bold text-xl mb-2">User Metadata</h2>
            <pre className="text-xs font-mono overflow-auto max-h-96">
              {JSON.stringify(user.user_metadata, null, 2)}
            </pre>
          </div>

          {/* App Metadata */}
          <div className="bg-zinc-100 dark:bg-zinc-900 p-4 rounded-lg">
            <h2 className="font-bold text-xl mb-2">App Metadata</h2>
            <pre className="text-xs font-mono overflow-auto max-h-96">
              {JSON.stringify(user.app_metadata, null, 2)}
            </pre>
          </div>
        </div>
      </div>
    </div>
  );
}