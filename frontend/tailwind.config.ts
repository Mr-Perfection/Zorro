import type { Config } from "tailwindcss";

export default {
  darkMode: ["class"],
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        zorro: {
          green: '#00C805',
          dark: '#121212',
          light: '#F5F5F5'
        },
        // Zorro Daily Brand Colors (Robinhood-inspired)
        'zorro-green': {
          DEFAULT: '#00C805', // Robinhood Green
          50: '#E6FCE7',
          100: '#CCFACD',
          200: '#99F49C',
          300: '#66EF6A',
          400: '#33E938',
          500: '#00C805',
          600: '#00A004',
          700: '#007803',
          800: '#005002',
          900: '#002801',
        },
        'zorro-black': {
          DEFAULT: '#000000', // Pure Black background
          50: '#4A4A4A',
          100: '#3D3D3D',
          200: '#2F2F2F',
          300: '#222222',
          400: '#1A1A1A', // Card surface
          500: '#141414',
          600: '#0D0D0D',
          700: '#070707',
          800: '#030303',
          900: '#000000',
        },
        'zorro-red': {
          DEFAULT: '#FF5000', // Loss/Danger color
          50: '#FFE5DC',
          100: '#FFCCB8',
          200: '#FFB294',
          300: '#FF9970',
          400: '#FF7F4C',
          500: '#FF5000',
          600: '#CC4000',
          700: '#993000',
          800: '#662000',
          900: '#331000',
        },
        'zorro-gray': {
          DEFAULT: '#8C8C8C', // Secondary text
          50: '#F5F5F5',
          100: '#E0E0E0',
          200: '#CCCCCC',
          300: '#B3B3B3',
          400: '#999999',
          500: '#8C8C8C',
          600: '#666666',
          700: '#4D4D4D',
          800: '#333333',
          900: '#1A1A1A',
        },
        'zorro-blue': {
          DEFAULT: '#00C4FF', // Info color
          500: '#00C4FF',
          600: '#00A0D6',
        },
        'zorro-yellow': {
          DEFAULT: '#FFB800', // Warning color
          500: '#FFB800',
          600: '#D69B00',
        },
        // Keep existing shadcn colors for compatibility
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        card: {
          DEFAULT: "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },
        popover: {
          DEFAULT: "hsl(var(--popover))",
          foreground: "hsl(var(--popover-foreground))",
        },
        primary: {
          DEFAULT: "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
        },
        secondary: {
          DEFAULT: "hsl(var(--secondary))",
          foreground: "hsl(var(--secondary-foreground))",
        },
        muted: {
          DEFAULT: "hsl(var(--muted))",
          foreground: "hsl(var(--muted-foreground))",
        },
        accent: {
          DEFAULT: "hsl(var(--accent))",
          foreground: "hsl(var(--accent-foreground))",
        },
        destructive: {
          DEFAULT: "hsl(var(--destructive))",
          foreground: "hsl(var(--destructive-foreground))",
        },
        border: "hsl(var(--border))",
        input: "hsl(var(--input))",
        ring: "hsl(var(--ring))",
        chart: {
          "1": "hsl(var(--chart-1))",
          "2": "hsl(var(--chart-2))",
          "3": "hsl(var(--chart-3))",
          "4": "hsl(var(--chart-4))",
          "5": "hsl(var(--chart-5))",
        },
      },
      fontFamily: {
        display: ['var(--font-display)'],
        sans: ['var(--font-sans)'],
        'mono': ['JetBrains Mono', 'monospace'],
      },
      fontSize: {
        // Custom font sizes for financial data
        'stock-price': ['2.5rem', { lineHeight: '1.2', fontWeight: '700' }],
        'stock-change': ['1.25rem', { lineHeight: '1.4', fontWeight: '600' }],
        'metric': ['0.875rem', { lineHeight: '1.2', fontWeight: '500' }],
      },
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
        '128': '32rem',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'slide-up': 'slideUp 0.3s ease-out',
        'slide-down': 'slideDown 0.3s ease-out',
        'fade-in': 'fadeIn 0.2s ease-out',
        'number-change': 'numberChange 0.6s ease-out',
      },
      keyframes: {
        slideUp: {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        slideDown: {
          '0%': { transform: 'translateY(-10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        numberChange: {
          '0%': { transform: 'scale(1.2)', color: '#FFB800' },
          '100%': { transform: 'scale(1)', color: 'inherit' },
        },
      },
      boxShadow: {
        'glow-green': '0 0 20px rgba(0, 200, 5, 0.3)',
        'glow-red': '0 0 20px rgba(255, 80, 0, 0.3)',
        'inner-glow': 'inset 0 0 20px rgba(0, 200, 5, 0.1)',
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'gradient-profit': 'linear-gradient(135deg, #00C805 0%, #00A004 100%)',
        'gradient-loss': 'linear-gradient(135deg, #FF5000 0%, #CC4000 100%)',
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
} satisfies Config;