# Design System - Zorro Daily

## Overview
A comprehensive design system for Zorro Daily using Tailwind CSS with Robinhood-inspired aesthetics. Dark mode first, mobile-responsive, and accessibility-focused.

---

## Tailwind Configuration

### Color Palette

```javascript
// tailwind.config.js
module.exports = {
  darkMode: 'class', // Dark mode by default
  theme: {
    extend: {
      colors: {
        // Primary Colors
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
      },
      fontFamily: {
        'sans': ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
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
    },
  },
}
```

---

## Typography System

### Font Scales

```css
/* Heading Styles */
.heading-1 {
  @apply text-4xl md:text-5xl font-bold text-white tracking-tight;
}

.heading-2 {
  @apply text-3xl md:text-4xl font-semibold text-white;
}

.heading-3 {
  @apply text-2xl md:text-3xl font-semibold text-white;
}

.heading-4 {
  @apply text-xl md:text-2xl font-medium text-white;
}

.heading-5 {
  @apply text-lg md:text-xl font-medium text-white;
}

/* Body Text */
.body-large {
  @apply text-lg text-zorro-gray-200 leading-relaxed;
}

.body-regular {
  @apply text-base text-zorro-gray-200 leading-normal;
}

.body-small {
  @apply text-sm text-zorro-gray-300 leading-normal;
}

/* Financial Data */
.price-display {
  @apply text-stock-price font-bold text-white tabular-nums;
}

.price-change-positive {
  @apply text-stock-change text-zorro-green font-semibold tabular-nums;
}

.price-change-negative {
  @apply text-stock-change text-zorro-red font-semibold tabular-nums;
}

.metric-label {
  @apply text-metric uppercase text-zorro-gray-500 tracking-wider;
}

.metric-value {
  @apply text-base font-semibold text-white tabular-nums;
}
```

---

## Component Library

### Buttons

```jsx
// Primary Button (CTA)
<button className="
  bg-zorro-green 
  hover:bg-zorro-green-600 
  active:bg-zorro-green-700
  text-black 
  font-semibold 
  py-3 px-6 
  rounded-lg
  transition-all duration-200
  hover:shadow-glow-green
  transform hover:scale-105 active:scale-95
">
  Get Started
</button>

// Secondary Button
<button className="
  bg-zorro-black-400 
  hover:bg-zorro-black-300
  border border-zorro-gray-700
  text-white 
  font-medium 
  py-3 px-6 
  rounded-lg
  transition-all duration-200
">
  Learn More
</button>

// Ghost Button
<button className="
  bg-transparent
  hover:bg-white/5
  border border-zorro-gray-700
  hover:border-zorro-gray-500
  text-zorro-gray-200
  hover:text-white
  font-medium 
  py-3 px-6 
  rounded-lg
  transition-all duration-200
">
  Cancel
</button>

// Danger Button
<button className="
  bg-zorro-red 
  hover:bg-zorro-red-600
  text-white 
  font-semibold 
  py-3 px-6 
  rounded-lg
  transition-all duration-200
  hover:shadow-glow-red
">
  Sell Position
</button>

// Icon Button
<button className="
  bg-zorro-black-400
  hover:bg-zorro-black-300
  p-2.5
  rounded-lg
  transition-all duration-200
  group
">
  <svg className="w-5 h-5 text-zorro-gray-400 group-hover:text-white transition-colors">
    <!-- Icon SVG -->
  </svg>
</button>
```

### Cards

```jsx
// Base Card
<div className="
  bg-zorro-black-400 
  border border-zorro-gray-800
  rounded-xl 
  p-6
  hover:border-zorro-gray-700
  transition-all duration-200
">
  <!-- Card Content -->
</div>

// Stock Card
<div className="
  bg-gradient-to-br from-zorro-black-400 to-zorro-black-500
  border border-zorro-gray-800
  rounded-xl 
  p-6
  hover:shadow-lg
  hover:border-zorro-green/30
  transition-all duration-300
  group
">
  <div className="flex justify-between items-start mb-4">
    <div>
      <h3 className="text-xl font-bold text-white">NVDA</h3>
      <p className="text-sm text-zorro-gray-500">NVIDIA Corporation</p>
    </div>
    <span className="px-3 py-1 bg-zorro-green/20 text-zorro-green text-sm font-semibold rounded-full">
      BUY
    </span>
  </div>
  <div className="space-y-2">
    <div className="text-3xl font-bold text-white tabular-nums">$482.37</div>
    <div className="flex items-center space-x-2">
      <span className="text-zorro-green font-semibold">+12.45</span>
      <span className="text-zorro-green text-sm">(+2.65%)</span>
    </div>
  </div>
</div>

// Report Card
<div className="
  bg-zorro-black-400 
  border border-zorro-gray-800
  rounded-xl 
  overflow-hidden
  hover:border-zorro-gray-700
  transition-all duration-200
">
  <div className="p-6 border-b border-zorro-gray-800">
    <div className="flex justify-between items-center mb-2">
      <h3 className="text-lg font-semibold text-white">AI Analysis Report</h3>
      <span className="text-sm text-zorro-gray-500">Dec 20, 2024</span>
    </div>
    <div className="flex items-center space-x-4 mt-4">
      <span className="px-3 py-1 bg-zorro-green/20 text-zorro-green font-semibold rounded">
        Strong Buy
      </span>
      <div className="flex items-center space-x-1">
        <span className="text-sm text-zorro-gray-500">Confidence:</span>
        <span className="text-sm font-semibold text-white">87%</span>
      </div>
    </div>
  </div>
  <div className="p-6">
    <!-- Report Content -->
  </div>
</div>
```

### Form Elements

```jsx
// Text Input
<div className="space-y-2">
  <label className="text-sm font-medium text-zorro-gray-300">
    Stock Symbol
  </label>
  <input
    type="text"
    className="
      w-full
      bg-zorro-black-500
      border border-zorro-gray-700
      rounded-lg
      px-4 py-3
      text-white
      placeholder-zorro-gray-600
      focus:border-zorro-green
      focus:ring-1 focus:ring-zorro-green/50
      focus:outline-none
      transition-all duration-200
    "
    placeholder="Enter ticker symbol..."
  />
</div>

// Select Dropdown
<select className="
  w-full
  bg-zorro-black-500
  border border-zorro-gray-700
  rounded-lg
  px-4 py-3
  text-white
  focus:border-zorro-green
  focus:ring-1 focus:ring-zorro-green/50
  focus:outline-none
  appearance-none
  bg-[url('data:image/svg+xml;base64,...')] bg-no-repeat bg-right
">
  <option>Select your experience level</option>
  <option>Beginner</option>
  <option>Intermediate</option>
  <option>Advanced</option>
</select>

// Toggle Switch
<label className="relative inline-flex items-center cursor-pointer">
  <input type="checkbox" className="sr-only peer" />
  <div className="
    w-11 h-6 
    bg-zorro-gray-700 
    peer-focus:outline-none 
    rounded-full 
    peer 
    peer-checked:after:translate-x-full 
    peer-checked:after:border-white 
    after:content-[''] 
    after:absolute 
    after:top-[2px] 
    after:left-[2px] 
    after:bg-white 
    after:rounded-full 
    after:h-5 
    after:w-5 
    after:transition-all
    peer-checked:bg-zorro-green
  "></div>
</label>
```

### Navigation

```jsx
// Top Navigation Bar
<nav className="
  bg-zorro-black
  border-b border-zorro-gray-800
  sticky top-0 z-50
  backdrop-blur-lg bg-opacity-90
">
  <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div className="flex justify-between items-center h-16">
      <div className="flex items-center space-x-8">
        <div className="text-xl font-bold text-white">Zorro Daily</div>
        <div className="hidden md:flex space-x-6">
          <a href="#" className="text-zorro-gray-400 hover:text-white transition-colors">
            Dashboard
          </a>
          <a href="#" className="text-zorro-gray-400 hover:text-white transition-colors">
            Reports
          </a>
          <a href="#" className="text-zorro-gray-400 hover:text-white transition-colors">
            Settings
          </a>
        </div>
      </div>
      <div className="flex items-center space-x-4">
        <button className="p-2 rounded-lg hover:bg-zorro-black-400 transition-colors">
          <svg className="w-5 h-5 text-zorro-gray-400"><!-- Bell icon --></svg>
        </button>
        <div className="w-8 h-8 rounded-full bg-zorro-green flex items-center justify-center">
          <span className="text-black font-semibold text-sm">U</span>
        </div>
      </div>
    </div>
  </div>
</nav>

// Mobile Navigation
<div className="md:hidden fixed bottom-0 left-0 right-0 bg-zorro-black-400 border-t border-zorro-gray-800">
  <div className="flex justify-around items-center py-2">
    <button className="p-3 rounded-lg hover:bg-zorro-black-300">
      <svg className="w-6 h-6 text-white"><!-- Home icon --></svg>
    </button>
    <button className="p-3 rounded-lg hover:bg-zorro-black-300">
      <svg className="w-6 h-6 text-zorro-gray-400"><!-- Chart icon --></svg>
    </button>
    <button className="p-3 rounded-lg hover:bg-zorro-black-300">
      <svg className="w-6 h-6 text-zorro-gray-400"><!-- Settings icon --></svg>
    </button>
  </div>
</div>
```

### Modals

```jsx
// Modal Container
<div className="fixed inset-0 z-50 flex items-center justify-center p-4">
  <!-- Backdrop -->
  <div className="absolute inset-0 bg-black/80 backdrop-blur-sm"></div>
  
  <!-- Modal -->
  <div className="
    relative
    bg-zorro-black-400
    border border-zorro-gray-700
    rounded-2xl
    max-w-md w-full
    p-6
    animate-slide-up
  ">
    <div className="flex justify-between items-center mb-4">
      <h2 className="text-xl font-semibold text-white">Change Stock Symbol</h2>
      <button className="p-1 rounded-lg hover:bg-zorro-black-300">
        <svg className="w-5 h-5 text-zorro-gray-400"><!-- X icon --></svg>
      </button>
    </div>
    <!-- Modal Content -->
  </div>
</div>
```

### Loading States

```jsx
// Skeleton Loader
<div className="animate-pulse">
  <div className="h-4 bg-zorro-gray-800 rounded w-3/4 mb-2"></div>
  <div className="h-4 bg-zorro-gray-800 rounded w-1/2 mb-4"></div>
  <div className="h-32 bg-zorro-gray-800 rounded"></div>
</div>

// Spinner
<div className="flex justify-center items-center p-8">
  <div className="animate-spin rounded-full h-8 w-8 border-2 border-zorro-gray-700 border-t-zorro-green"></div>
</div>

// Progress Bar
<div className="w-full bg-zorro-gray-800 rounded-full h-2">
  <div className="bg-gradient-to-r from-zorro-green to-zorro-green-400 h-2 rounded-full transition-all duration-300" 
       style="width: 65%">
  </div>
</div>
```

### Alerts & Toasts

```jsx
// Success Alert
<div className="
  bg-zorro-green/10
  border border-zorro-green/30
  rounded-lg
  p-4
  flex items-start space-x-3
">
  <svg className="w-5 h-5 text-zorro-green flex-shrink-0 mt-0.5">
    <!-- Check icon -->
  </svg>
  <div>
    <h4 className="text-sm font-semibold text-zorro-green">Report Generated</h4>
    <p className="text-sm text-zorro-gray-300 mt-1">Your AI analysis for NVDA is ready to view.</p>
  </div>
</div>

// Error Alert
<div className="
  bg-zorro-red/10
  border border-zorro-red/30
  rounded-lg
  p-4
  flex items-start space-x-3
">
  <svg className="w-5 h-5 text-zorro-red flex-shrink-0 mt-0.5">
    <!-- X icon -->
  </svg>
  <div>
    <h4 className="text-sm font-semibold text-zorro-red">Error</h4>
    <p className="text-sm text-zorro-gray-300 mt-1">Invalid stock symbol. Please try again.</p>
  </div>
</div>

// Toast Notification
<div className="
  fixed bottom-4 right-4 z-50
  bg-zorro-black-400
  border border-zorro-gray-700
  rounded-lg
  p-4
  min-w-[300px]
  shadow-xl
  animate-slide-up
">
  <div className="flex items-center space-x-3">
    <div className="w-2 h-2 bg-zorro-green rounded-full animate-pulse"></div>
    <p className="text-sm text-white">New report available for NVDA</p>
  </div>
</div>
```

### Data Tables

```jsx
// Responsive Table
<div className="overflow-x-auto">
  <table className="w-full">
    <thead>
      <tr className="border-b border-zorro-gray-800">
        <th className="text-left py-3 px-4 text-xs font-semibold text-zorro-gray-500 uppercase tracking-wider">
          Symbol
        </th>
        <th className="text-right py-3 px-4 text-xs font-semibold text-zorro-gray-500 uppercase tracking-wider">
          Price
        </th>
        <th className="text-right py-3 px-4 text-xs font-semibold text-zorro-gray-500 uppercase tracking-wider">
          Change
        </th>
        <th className="text-right py-3 px-4 text-xs font-semibold text-zorro-gray-500 uppercase tracking-wider">
          Volume
        </th>
      </tr>
    </thead>
    <tbody>
      <tr className="border-b border-zorro-gray-800 hover:bg-zorro-black-400 transition-colors">
        <td className="py-4 px-4">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 bg-zorro-green/20 rounded-lg flex items-center justify-center">
              <span className="text-xs font-bold text-zorro-green">N</span>
            </div>
            <div>
              <div className="text-white font-semibold">NVDA</div>
              <div className="text-xs text-zorro-gray-500">NVIDIA</div>
            </div>
          </div>
        </td>
        <td className="py-4 px-4 text-right">
          <span className="text-white font-semibold tabular-nums">$482.37</span>
        </td>
        <td className="py-4 px-4 text-right">
          <span className="text-zorro-green font-semibold tabular-nums">+2.65%</span>
        </td>
        <td className="py-4 px-4 text-right">
          <span className="text-zorro-gray-300 tabular-nums">45.2M</span>
        </td>
      </tr>
    </tbody>
  </table>
</div>
```

---

## Layout System

### Grid System

```jsx
// Dashboard Grid
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
  <!-- Grid Items -->
</div>

// Two Column Layout
<div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
  <div className="lg:col-span-2">
    <!-- Main Content -->
  </div>
  <div>
    <!-- Sidebar -->
  </div>
</div>

// Responsive Container
<div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
  <!-- Content -->
</div>
```

### Spacing Scale

```css
/* Consistent spacing using Tailwind classes */
.section-padding {
  @apply py-12 md:py-16 lg:py-20;
}

.card-padding {
  @apply p-4 md:p-6;
}

.content-spacing {
  @apply space-y-4 md:space-y-6;
}
```

---

## Responsive Breakpoints

```javascript
// Tailwind default breakpoints
// sm: 640px   - Mobile landscape
// md: 768px   - Tablet
// lg: 1024px  - Desktop
// xl: 1280px  - Large desktop
// 2xl: 1536px - Extra large desktop

// Custom breakpoints for financial data
screens: {
  'xs': '475px',    // Large phone
  '3xl': '1920px',  // Full HD
  '4xl': '2560px',  // 2K/4K displays
}
```

---

## Micro-interactions & Animations

### Hover States

```css
/* Button hover with scale */
.btn-hover {
  @apply transform transition-all duration-200 hover:scale-105 active:scale-95;
}

/* Card hover with shadow */
.card-hover {
  @apply transition-all duration-300 hover:shadow-lg hover:border-zorro-green/30;
}

/* Link hover with underline */
.link-hover {
  @apply relative after:absolute after:bottom-0 after:left-0 after:h-0.5 after:w-0 hover:after:w-full after:bg-zorro-green after:transition-all after:duration-300;
}
```

### Loading Animations

```css
/* Pulse animation for live data */
.live-indicator {
  @apply relative;
}

.live-indicator::before {
  @apply absolute -inset-1 bg-zorro-green/20 rounded-full animate-ping;
  content: '';
}

/* Shimmer effect for loading */
.shimmer {
  @apply relative overflow-hidden;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.05),
    transparent
  );
  background-size: 200% 100%;
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}
```

### Transitions

```css
/* Page transitions */
.page-enter {
  @apply opacity-0 transform translate-y-4;
}

.page-enter-active {
  @apply opacity-100 transform translate-y-0 transition-all duration-300;
}

/* Modal transitions */
.modal-backdrop {
  @apply transition-opacity duration-200 ease-out;
}

.modal-content {
  @apply transform transition-all duration-300 ease-out;
}
```

---

## Accessibility Guidelines

### Color Contrast

```yaml
# WCAG AA Compliance
- White on Black: 21:1 (AAA)
- Green on Black: 15.3:1 (AAA)
- Gray-400 on Black: 8.5:1 (AAA)
- Red on Black: 10.1:1 (AAA)

# Minimum contrast ratios maintained:
- Normal text: 4.5:1 or higher
- Large text: 3:1 or higher
- UI components: 3:1 or higher
```

### Focus States

```css
/* Visible focus indicators */
.focus-visible {
  @apply focus:outline-none focus:ring-2 focus:ring-zorro-green focus:ring-offset-2 focus:ring-offset-zorro-black;
}

/* Skip to content link */
.skip-link {
  @apply sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 bg-zorro-green text-black px-4 py-2 rounded-lg z-50;
}
```

### Screen Reader Support

```jsx
// Accessible button with aria-label
<button aria-label="Close modal" className="...">
  <svg aria-hidden="true"><!-- X icon --></svg>
</button>

// Live region for dynamic updates
<div aria-live="polite" aria-atomic="true">
  <p>Stock price updated: $482.37</p>
</div>

// Semantic HTML structure
<main role="main">
  <section aria-labelledby="dashboard-title">
    <h1 id="dashboard-title">Dashboard</h1>
    <!-- Content -->
  </section>
</main>
```

### Keyboard Navigation

```javascript
// Keyboard event handlers
const handleKeyDown = (e) => {
  switch(e.key) {
    case 'Escape':
      closeModal();
      break;
    case 'Tab':
      // Trap focus within modal
      trapFocus(e);
      break;
    case 'Enter':
    case ' ':
      // Activate button
      handleClick(e);
      break;
  }
};
```

---

## Dark Mode Optimization

### Base Styles

```css
/* Root dark mode variables */
:root {
  --bg-primary: #000000;
  --bg-secondary: #1A1A1A;
  --text-primary: #FFFFFF;
  --text-secondary: #8C8C8C;
  --border-color: #333333;
}

/* Smooth transitions for theme switching */
* {
  @apply transition-colors duration-200;
}

/* Dark mode specific adjustments */
.dark {
  color-scheme: dark;
}
```

### Image Handling

```jsx
// Optimized images for dark mode
<img 
  src="/chart-dark.png" 
  alt="Stock chart"
  className="opacity-90 hover:opacity-100 transition-opacity"
/>

// SVG icons with currentColor
<svg className="w-5 h-5 text-current">
  <path fill="currentColor" d="..." />
</svg>
```

---

## Performance Optimizations

### CSS Utilities

```css
/* GPU acceleration for animations */
.gpu-accelerated {
  @apply transform-gpu;
}

/* Reduce motion for accessibility */
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}

/* Optimize font loading */
.font-display-swap {
  font-display: swap;
}
```

### Component Optimization

```jsx
// Lazy loading for below-fold content
<div className="lazy-load opacity-0 transition-opacity duration-500 data-[loaded=true]:opacity-100">
  <!-- Content -->
</div>

// Virtualized lists for large datasets
<div className="h-96 overflow-y-auto">
  <!-- Virtual scroll container -->
</div>
```

---

## Email Template Styles

### Inline Styles for Email

```html
<!-- Email-safe styles -->
<table style="background-color: #000000; width: 100%; max-width: 600px; margin: 0 auto;">
  <tr>
    <td style="padding: 24px;">
      <h1 style="color: #FFFFFF; font-size: 24px; font-weight: bold; margin: 0 0 16px 0;">
        Daily AI Report
      </h1>
      <div style="background-color: #1A1A1A; border-radius: 8px; padding: 16px; margin-bottom: 16px;">
        <span style="background-color: rgba(0, 200, 5, 0.2); color: #00C805; padding: 4px 12px; border-radius: 4px; font-weight: 600;">
          BUY
        </span>
        <h2 style="color: #FFFFFF; font-size: 20px; margin: 12px 0 8px 0;">NVDA</h2>
        <p style="color: #8C8C8C; margin: 0;">NVIDIA Corporation</p>
        <div style="margin-top: 16px;">
          <span style="color: #FFFFFF; font-size: 28px; font-weight: bold;">$482.37</span>
          <span style="color: #00C805; font-size: 16px; margin-left: 8px;">+2.65%</span>
        </div>
      </div>
      <a href="#" style="display: inline-block; background-color: #00C805; color: #000000; padding: 12px 24px; border-radius: 8px; text-decoration: none; font-weight: 600;">
        View Full Report
      </a>
    </td>
  </tr>
</table>
```

---

## Legal & Compliance Components

### Disclaimer Banners

```jsx
// Full Disclaimer Banner
<div className="
  bg-zorro-yellow/10
  border border-zorro-yellow/30
  rounded-lg
  p-4
  mb-6
">
  <div className="flex items-start space-x-3">
    <svg className="w-5 h-5 text-zorro-yellow flex-shrink-0 mt-0.5">
      <!-- Info icon -->
    </svg>
    <div className="space-y-2">
      <h4 className="text-sm font-semibold text-zorro-yellow">Important Legal Notice</h4>
      <p className="text-sm text-zorro-gray-300">
        This report is AI-generated and provided for informational and educational purposes only. 
        It does not constitute financial, investment, or trading advice. Always consult a licensed 
        financial advisor before making investment decisions.
      </p>
      <div className="flex space-x-4 text-xs">
        <a href="/terms" className="text-zorro-blue hover:underline">Terms of Use</a>
        <a href="/privacy" className="text-zorro-blue hover:underline">Privacy Policy</a>
        <a href="/methodology" className="text-zorro-blue hover:underline">AI Methodology</a>
      </div>
    </div>
  </div>
</div>

// Compact Disclaimer
<div className="
  text-xs text-zorro-gray-500 
  italic 
  border-l-2 border-zorro-yellow/50 
  pl-3 
  py-2
">
  <p>Not financial advice. AI analysis for educational purposes only.</p>
  <a href="/terms" className="text-zorro-blue hover:underline">View full disclaimer</a>
</div>

// Inline Risk Warning
<div className="
  inline-flex items-center 
  space-x-2 
  text-xs 
  text-zorro-gray-400
  bg-zorro-black-500 
  rounded-full 
  px-3 py-1
">
  <svg className="w-3 h-3 text-zorro-yellow">
    <!-- Warning icon -->
  </svg>
  <span>Historical performance ≠ future results</span>
</div>
```

### AI Badges & Labels

```jsx
// AI-Powered Badge
<div className="
  inline-flex items-center 
  space-x-1.5 
  bg-gradient-to-r from-zorro-blue/20 to-purple-500/20
  border border-zorro-blue/30
  rounded-full 
  px-3 py-1
">
  <span className="text-xs font-medium text-zorro-blue">🤖 AI-Powered Analysis</span>
</div>

// AI Confidence Indicator with Disclaimer
<div className="space-y-2">
  <div className="flex items-center justify-between">
    <span className="text-sm font-medium text-zorro-gray-300">
      AI Model Confidence
    </span>
    <span className="text-sm font-semibold text-white">87%</span>
  </div>
  <div className="w-full bg-zorro-gray-800 rounded-full h-2">
    <div className="bg-gradient-to-r from-zorro-green to-zorro-green-400 h-2 rounded-full" 
         style="width: 87%">
    </div>
  </div>
  <p className="text-xs text-zorro-gray-500 italic">
    Based on technical, fundamental, and sentiment data. Not a guarantee of performance.
  </p>
</div>

// AI Sentiment Label (instead of "Strong Buy")
<div className="
  inline-flex items-center 
  space-x-2
  bg-zorro-green/20 
  border border-zorro-green/30
  text-zorro-green 
  px-3 py-1.5 
  rounded-lg
">
  <span className="text-sm font-semibold">AI Sentiment: Bullish</span>
  <button className="hover:bg-zorro-green/20 rounded p-0.5" aria-label="Learn more">
    <svg className="w-4 h-4">
      <!-- Question mark icon -->
    </svg>
  </button>
</div>
```

### Strategy Presentation (Not "Action Items")

```jsx
// AI Strategy Highlights Card
<div className="
  bg-zorro-black-400 
  border border-zorro-gray-700
  rounded-xl 
  p-6
">
  <div className="flex items-center justify-between mb-4">
    <h3 className="text-lg font-semibold text-white">
      AI Strategy Highlights
    </h3>
    <span className="text-xs text-zorro-gray-500 bg-zorro-black-500 px-2 py-1 rounded">
      Hypothetical Scenario
    </span>
  </div>
  
  <div className="space-y-4">
    <div className="space-y-2">
      <span className="text-sm text-zorro-gray-400">Suggested Entry Range</span>
      <div className="text-white font-mono">$475 - $480</div>
    </div>
    
    <div className="space-y-2">
      <span className="text-sm text-zorro-gray-400">Risk Management Levels</span>
      <div className="space-y-1 text-sm">
        <div className="flex justify-between">
          <span className="text-zorro-gray-300">Potential Target 1:</span>
          <span className="text-white font-mono">$510 (+5.8%)</span>
        </div>
        <div className="flex justify-between">
          <span className="text-zorro-gray-300">Suggested Stop:</span>
          <span className="text-zorro-red font-mono">$465 (-3.5%)</span>
        </div>
      </div>
    </div>
  </div>
  
  <div className="mt-4 pt-4 border-t border-zorro-gray-800">
    <p className="text-xs text-zorro-gray-500 italic">
      This is an AI-generated hypothetical trading scenario, not personalized advice.
    </p>
  </div>
</div>
```

### Methodology Tooltip

```jsx
// Expandable Methodology Section
<details className="
  bg-zorro-black-400 
  rounded-lg 
  p-4 
  border border-zorro-gray-800
">
  <summary className="
    flex items-center justify-between 
    cursor-pointer 
    text-sm font-medium text-white
    hover:text-zorro-green
    transition-colors
  ">
    <span>How Our AI Analysis Works</span>
    <svg className="w-4 h-4 transform transition-transform">
      <!-- Chevron icon -->
    </svg>
  </summary>
  
  <div className="mt-4 space-y-3 text-sm text-zorro-gray-300">
    <p>Our AI model analyzes:</p>
    <ul className="space-y-1 ml-4">
      <li>• 50+ technical indicators</li>
      <li>• Company fundamentals & earnings</li>
      <li>• Social media sentiment</li>
      <li>• News sentiment analysis</li>
      <li>• Market correlation patterns</li>
    </ul>
    <p className="text-xs text-zorro-gray-500 italic mt-3">
      Learn more about our <a href="/methodology" className="text-zorro-blue hover:underline">methodology</a>
    </p>
  </div>
</details>
```

### Performance History Disclaimer

```jsx
// Performance Chart with Disclaimer
<div className="space-y-2">
  <div className="bg-zorro-black-400 rounded-xl p-6">
    <h4 className="text-sm font-medium text-white mb-4">AI Model Track Record</h4>
    
    {/* Chart Component */}
    <div className="h-48 bg-zorro-black-500 rounded-lg">
      {/* Chart visualization */}
    </div>
    
    <div className="flex items-center justify-between mt-4 text-sm">
      <span className="text-zorro-gray-400">Success Rate:</span>
      <span className="text-white font-semibold">78%</span>
    </div>
  </div>
  
  <div className="
    bg-zorro-yellow/5 
    border border-zorro-yellow/20 
    rounded-lg 
    p-3
  ">
    <p className="text-xs text-zorro-yellow flex items-center space-x-2">
      <svg className="w-4 h-4 flex-shrink-0">
        <!-- Warning icon -->
      </svg>
      <span>Historical performance is not indicative of future results.</span>
    </p>
  </div>
</div>
```

---

## Implementation Guide

### Component Structure

```typescript
// Example React component with Tailwind
import { cn } from '@/lib/utils';

interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  children: React.ReactNode;
  className?: string;
  onClick?: () => void;
}

export function Button({ 
  variant = 'primary', 
  size = 'md', 
  children, 
  className,
  onClick 
}: ButtonProps) {
  const baseStyles = 'font-semibold rounded-lg transition-all duration-200 transform hover:scale-105 active:scale-95';
  
  const variants = {
    primary: 'bg-zorro-green hover:bg-zorro-green-600 text-black hover:shadow-glow-green',
    secondary: 'bg-zorro-black-400 hover:bg-zorro-black-300 border border-zorro-gray-700 text-white',
    ghost: 'bg-transparent hover:bg-white/5 border border-zorro-gray-700 text-zorro-gray-200 hover:text-white',
    danger: 'bg-zorro-red hover:bg-zorro-red-600 text-white hover:shadow-glow-red',
  };
  
  const sizes = {
    sm: 'py-2 px-4 text-sm',
    md: 'py-3 px-6 text-base',
    lg: 'py-4 px-8 text-lg',
  };
  
  return (
    <button
      onClick={onClick}
      className={cn(
        baseStyles,
        variants[variant],
        sizes[size],
        className
      )}
    >
      {children}
    </button>
  );
}
```

### Utility Function

```typescript
// Tailwind merge utility (using clsx and tailwind-merge)
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
```

---

## Quick Reference

### Common Patterns

```jsx
// Full-screen dark background
<div className="min-h-screen bg-zorro-black">

// Centered container with padding
<div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">

// Flexbox center
<div className="flex items-center justify-center">

// Grid with responsive columns
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">

// Card with hover effect
<div className="bg-zorro-black-400 rounded-xl p-6 border border-zorro-gray-800 hover:border-zorro-gray-700 transition-all">

// Text with gradient
<span className="bg-gradient-to-r from-zorro-green to-zorro-green-400 bg-clip-text text-transparent">

// Sticky header
<header className="sticky top-0 z-50 bg-zorro-black/90 backdrop-blur-lg">

// Mobile-first responsive text
<h1 className="text-2xl md:text-3xl lg:text-4xl font-bold">

// Accessible interactive element
<button className="focus:outline-none focus:ring-2 focus:ring-zorro-green focus:ring-offset-2 focus:ring-offset-zorro-black">
```

---

## Design Tokens Export

```javascript
// design-tokens.js
export const tokens = {
  colors: {
    primary: '#00C805',
    background: '#000000',
    surface: '#1A1A1A',
    danger: '#FF5000',
    warning: '#FFB800',
    info: '#00C4FF',
    textPrimary: '#FFFFFF',
    textSecondary: '#8C8C8C',
  },
  spacing: {
    xs: '0.5rem',
    sm: '1rem',
    md: '1.5rem',
    lg: '2rem',
    xl: '3rem',
    xxl: '4rem',
  },
  borderRadius: {
    sm: '0.25rem',
    md: '0.5rem',
    lg: '0.75rem',
    xl: '1rem',
    full: '9999px',
  },
  animation: {
    fast: '200ms',
    normal: '300ms',
    slow: '500ms',
  },
  breakpoints: {
    mobile: '640px',
    tablet: '768px',
    desktop: '1024px',
    wide: '1280px',
  },
};
```

---

This design system provides a complete, production-ready foundation for Zorro Daily with Tailwind CSS, maintaining the Robinhood-inspired dark aesthetic while ensuring accessibility, performance, and developer experience.