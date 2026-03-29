import type { Metadata } from "next";
import { Inter, Space_Grotesk } from "next/font/google";
import { Analytics } from "@vercel/analytics/react";
import "./globals.css";

const inter = Inter({ 
  subsets: ['latin'], 
  variable: '--font-sans',
  display: 'swap',
});

const space = Space_Grotesk({ 
  subsets: ['latin'], 
  variable: '--font-display',
  display: 'swap',
});

const defaultUrl = process.env.VERCEL_URL
  ? `https://${process.env.VERCEL_URL}`
  : "http://localhost:3000";

export const metadata: Metadata = {
  metadataBase: new URL(defaultUrl),
  title: "Zorro – Deploy AI Trading Agents in Minutes",
  description: "Zorro is the fastest way to build, run, and scale AI-powered trading workflows and APIs on top of TradingAgents.",
};

function ThemeInitializer() {
  // This runs before hydration to avoid theme flash
  const code = `
    (function() {
      const root = document.documentElement;
      const KEY = 'zorro-theme';
      
      function applyTheme(theme) {
        if (theme === 'dark') {
          root.classList.add('dark');
        } else {
          root.classList.remove('dark');
        }
      }
      
      // Check for saved theme preference
      const saved = localStorage.getItem(KEY);
      
      if (saved) {
        applyTheme(saved);
      } else {
        // Default to dark mode between 7pm and 7am
        const hour = new Date().getHours();
        const isDarkTime = hour >= 19 || hour < 7;
        const defaultTheme = isDarkTime ? 'dark' : 'light';
        applyTheme(defaultTheme);
        localStorage.setItem(KEY, defaultTheme);
      }
      
      // Make toggle function globally available
      window.toggleTheme = function() {
        const currentTheme = root.classList.contains('dark') ? 'dark' : 'light';
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        applyTheme(newTheme);
        localStorage.setItem(KEY, newTheme);
        console.log('Theme toggled to:', newTheme);
      };
      
      // Log initial theme for debugging
      console.log('Theme initialized:', root.classList.contains('dark') ? 'dark' : 'light');
    })();
  `;
  return <script dangerouslySetInnerHTML={{ __html: code }} />
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <ThemeInitializer />
      </head>
      <body className={`${inter.variable} ${space.variable} bg-white text-zinc-900 dark:bg-zinc-950 dark:text-zinc-100 font-sans`}>
        {children}
        <Analytics />
      </body>
    </html>
  );
}
