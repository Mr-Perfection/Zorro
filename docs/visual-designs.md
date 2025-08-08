# Visual Designs - Zorro Daily

## Overview
High-fidelity visual design specifications for Zorro Daily, featuring a Robinhood-inspired dark theme with modern financial aesthetics.

---

## Visual Design Language

### Design Principles
1. **Dark-First**: Optimized for extended viewing in low-light trading environments
2. **Data-Dense**: Maximum information density without clutter
3. **High Contrast**: Clear readability with WCAG AAA compliance
4. **Motion with Purpose**: Animations that enhance understanding, not distract
5. **Familiar Patterns**: Leverage existing financial app conventions

---

## Color System

### Primary Palette
```css
/* Core Colors */
--zorro-green: #00C805;      /* Profits, CTAs, Success */
--zorro-black: #000000;      /* Primary background */
--zorro-red: #FF5000;        /* Losses, Warnings */
--zorro-white: #FFFFFF;      /* Primary text */

/* Surface Colors */
--surface-primary: #000000;   /* Main background */
--surface-elevated: #1A1A1A;  /* Cards, modals */
--surface-overlay: #2F2F2F;   /* Dropdowns, tooltips */

/* Semantic Colors */
--color-buy: #00C805;         /* Buy signals */
--color-sell: #FF5000;        /* Sell signals */
--color-hold: #FFB800;        /* Hold signals */
--color-info: #00C4FF;        /* Information */
```

### Gradient System
```css
/* Profit Gradient */
background: linear-gradient(135deg, #00C805 0%, #00A004 100%);

/* Loss Gradient */
background: linear-gradient(135deg, #FF5000 0%, #CC4000 100%);

/* Premium Gradient */
background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%);

/* Card Hover Gradient */
background: linear-gradient(to bottom, rgba(0, 200, 5, 0.1), transparent);
```

### Color Application Rules
- **Green**: Positive values, buy signals, success states, primary CTAs
- **Red**: Negative values, sell signals, danger actions
- **Yellow**: Warnings, hold signals, caution states
- **Blue**: Informational content, links, secondary actions
- **Gray**: Secondary text, borders, disabled states

---

## Typography

### Font Stack
```css
--font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
--font-mono: 'JetBrains Mono', 'Courier New', monospace;
```

### Type Scale
```css
/* Display */
--text-display: 3rem/1.1;     /* 48px - Hero numbers */
--text-headline: 2.25rem/1.2; /* 36px - Page titles */

/* Content */
--text-title: 1.5rem/1.3;     /* 24px - Section titles */
--text-large: 1.125rem/1.5;   /* 18px - Emphasized body */
--text-base: 1rem/1.5;        /* 16px - Body text */
--text-small: 0.875rem/1.4;   /* 14px - Secondary text */
--text-tiny: 0.75rem/1.3;     /* 12px - Captions */

/* Financial */
--text-price: 2.5rem/1.2;     /* 40px - Stock prices */
--text-change: 1.25rem/1.4;   /* 20px - Price changes */
--text-metric: 0.875rem/1.2;  /* 14px - Metric labels */
```

### Typography Hierarchy
1. **Stock Price**: Large, bold, tabular-nums
2. **Price Change**: Medium, colored (green/red), with percentage
3. **Headers**: Bold, high contrast
4. **Body**: Regular weight, optimal line height
5. **Disclaimers**: Small, italic, low contrast

---

## Component Visual Specifications

### Cards

#### Stock Card Design
```
┌─────────────────────────────────┐
│ Background: #1A1A1A             │
│ Border: 1px solid #333333       │
│ Border-radius: 12px             │
│ Padding: 24px                   │
│ Shadow: 0 4px 6px rgba(0,0,0,0.3)│
│                                 │
│ Hover:                          │
│ - Border: #00C805/30            │
│ - Shadow: 0 0 20px #00C805/20   │
│ - Transform: translateY(-2px)   │
└─────────────────────────────────┘
```

**Content Layout**:
- Symbol: 20px, bold, white
- Company: 14px, regular, gray-500
- Price: 40px, bold, white, tabular-nums
- Change: 20px, semibold, colored
- AI Badge: Pill shape, colored background/20

#### Report Card Design
```
┌─────────────────────────────────┐
│ Header Gradient:                │
│ linear-gradient(to bottom,      │
│   rgba(0,200,5,0.2),           │
│   transparent)                  │
│                                 │
│ Content Area:                   │
│ Background: #1A1A1A             │
│ Divider: 1px solid #333         │
└─────────────────────────────────┘
```

### Buttons

#### Primary Button (CTA)
```
Background: #00C805
Text: #000000 (black on green)
Padding: 12px 24px
Border-radius: 8px
Font-weight: 600

Hover:
- Background: #00A004
- Shadow: 0 0 20px rgba(0,200,5,0.3)
- Transform: scale(1.05)

Active:
- Transform: scale(0.95)
```

#### Secondary Button
```
Background: #1A1A1A
Border: 1px solid #666666
Text: #FFFFFF
Padding: 12px 24px
Border-radius: 8px

Hover:
- Background: #2F2F2F
- Border: #8C8C8C
```

### Forms

#### Input Field Design
```
Background: #0D0D0D
Border: 1px solid #333333
Border-radius: 8px
Padding: 12px 16px
Font-size: 16px
Color: #FFFFFF

Focus:
- Border: #00C805
- Shadow: 0 0 0 3px rgba(0,200,5,0.1)

Error:
- Border: #FF5000
- Shadow: 0 0 0 3px rgba(255,80,0,0.1)
```

### Navigation

#### Top Navigation Bar
```
Background: rgba(0,0,0,0.95)
Backdrop-filter: blur(10px)
Border-bottom: 1px solid #1A1A1A
Height: 64px
Position: sticky top
Z-index: 50
```

**Logo Treatment**:
- Font: Inter Bold, 20px
- Color: White
- Optional green accent dot

**Nav Items**:
- Default: #8C8C8C
- Hover: #FFFFFF
- Active: #00C805 with underline

### Data Visualizations

#### Confidence Meter
```
Track: #333333, height: 8px, rounded
Fill: Gradient green to green-400
Animation: Width transition 600ms ease-out
Label: 14px, medium weight
Disclaimer: 12px, italic, gray-500
```

#### Price Charts
```
Background: #0D0D0D
Grid: #1A1A1A
Positive: #00C805
Negative: #FF5000
Crosshair: #666666
Tooltip: #2F2F2F with white text
```

---

## Interaction States

### Hover Effects
- **Cards**: Subtle lift (translateY(-2px)) + border glow
- **Buttons**: Scale(1.05) + color shift
- **Links**: Underline animation
- **Inputs**: Border color change

### Focus States
- **Keyboard Focus**: 2px solid #00C805 outline with 2px offset
- **Focus Within**: Parent container border highlight
- **Skip Links**: Visible on focus

### Loading States
```css
/* Skeleton Loader */
background: linear-gradient(
  90deg,
  #1A1A1A 25%,
  #2F2F2F 50%,
  #1A1A1A 75%
);
animation: shimmer 2s infinite;
```

### Disabled States
- Opacity: 0.5
- Cursor: not-allowed
- No hover effects

---

## Page Layouts

### Dashboard Layout
```
┌──────────────────────────────────┐
│ Navigation (64px)                │
├──────────────────────────────────┤
│                                  │
│  ┌─────────────┬──────────────┐  │
│  │ Main        │ Sidebar      │  │
│  │ (8 cols)    │ (4 cols)     │  │
│  │             │               │  │
│  │ Stock Card  │ Quick Stats  │  │
│  │ Report      │ Actions      │  │
│  │ Performance │ Community    │  │
│  └─────────────┴──────────────┘  │
│                                  │
└──────────────────────────────────┘
```

### Report Detail Layout
```
┌──────────────────────────────────┐
│ Back Navigation                  │
├──────────────────────────────────┤
│                                  │
│  Executive Summary (Full width)  │
│  ┌────────────────────────────┐  │
│  │ Green gradient accent       │  │
│  │ Key metrics in grid         │  │
│  └────────────────────────────┘  │
│                                  │
│  Tab Navigation                  │
│  ┌────────────────────────────┐  │
│  │ Tab content area            │  │
│  │ Charts and analysis         │  │
│  └────────────────────────────┘  │
│                                  │
│  Disclaimer Footer               │
└──────────────────────────────────┘
```

---

## Iconography

### Icon Style
- **Style**: Outlined, 2px stroke
- **Size**: 16px (small), 20px (default), 24px (large)
- **Color**: CurrentColor for flexibility

### Common Icons
```
Navigation:     ☰ ← → ✕
Finance:        📈 📉 💰 🎯
Actions:        + ✎ ⚙️ 🔍
Status:         ✓ ⚠️ ℹ️ ✕
Social:         💬 👥 🔔
```

---

## Motion Design

### Animation Timing
```css
--animation-fast: 200ms;
--animation-normal: 300ms;
--animation-slow: 500ms;
--easing-default: cubic-bezier(0.4, 0, 0.2, 1);
```

### Page Transitions
- **Fade In**: Opacity 0 to 1, 300ms
- **Slide Up**: TranslateY(10px) to 0, 300ms
- **Scale**: Scale(0.95) to 1, 200ms

### Micro-interactions
- **Button Press**: Scale(0.95), 100ms
- **Card Hover**: TranslateY(-2px), 200ms
- **Number Change**: Scale(1.2) to 1, color flash, 600ms
- **Loading Pulse**: Opacity 0.5 to 1, 2s infinite

---

## Responsive Behavior

### Mobile Adaptations
- **Navigation**: Bottom fixed tabs
- **Cards**: Full width, reduced padding
- **Modals**: Full screen with slide-up animation
- **Typography**: Slightly reduced scale
- **Touch Targets**: Minimum 44x44px

### Tablet Adaptations
- **Layout**: 2-column grid
- **Navigation**: Collapsible sidebar
- **Cards**: Medium width
- **Modals**: Centered with overlay

### Desktop Optimizations
- **Layout**: Multi-column with sidebar
- **Data Density**: More information visible
- **Hover States**: Enhanced interactions
- **Keyboard**: Full keyboard navigation

---

## Dark Mode Optimization

### Contrast Ratios
- **Primary Text on Background**: 21:1 (AAA)
- **Green on Black**: 15.3:1 (AAA)
- **Secondary Text**: 8.5:1 (AAA)
- **Minimum Interactive**: 4.5:1 (AA)

### Eye Comfort
- **Pure Black Background**: Reduces eye strain on OLED
- **Subtle Gradients**: Add depth without brightness
- **Muted Colors**: Reduced saturation for comfort
- **Strategic Color**: Green/Red only for key data

---

## Email Design

### Template Structure
```html
<!-- Dark Background -->
<table bgcolor="#000000" width="600">
  <!-- Header -->
  <tr bgcolor="#000000">
    <td padding="24px">
      <!-- Logo and Title -->
    </td>
  </tr>
  
  <!-- Content Card -->
  <tr>
    <td bgcolor="#1A1A1A" border-radius="8px">
      <!-- Report Summary -->
    </td>
  </tr>
  
  <!-- CTA Button -->
  <tr>
    <td align="center">
      <a bgcolor="#00C805" color="#000000">
        View Full Report
      </a>
    </td>
  </tr>
</table>
```

---

## Performance Considerations

### Image Optimization
- **Format**: WebP with PNG fallback
- **Loading**: Lazy load below fold
- **Size**: <50KB for cards, <200KB for charts
- **Blur-up**: Low quality placeholder

### CSS Optimization
- **Critical CSS**: Inline above-fold styles
- **Purge**: Remove unused Tailwind classes
- **Minification**: Production build optimization

### Animation Performance
- **GPU Acceleration**: Transform and opacity only
- **Will-change**: For frequently animated elements
- **Reduce Motion**: Respect user preferences

---

This visual design specification provides complete guidance for implementing Zorro Daily's UI with professional financial app aesthetics.