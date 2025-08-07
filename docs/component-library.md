# Component Library - Zorro Daily

## Overview
Comprehensive component specifications for Zorro Daily using React + TypeScript + Tailwind CSS.

---

## Core Components

### 1. Layout Components

#### AppLayout
**Purpose**: Main application layout wrapper
**Props**:
```typescript
interface AppLayoutProps {
  children: React.ReactNode;
  showNav?: boolean;
  showFooter?: boolean;
}
```
**Usage**: Wraps all authenticated pages with navigation and footer
**Variants**: Full layout, minimal layout (auth pages), mobile layout

#### Container
**Purpose**: Consistent max-width and padding wrapper
**Props**:
```typescript
interface ContainerProps {
  children: React.ReactNode;
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'full';
  className?: string;
}
```
**Default**: `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8`

---

### 2. Navigation Components

#### NavBar
**Purpose**: Top navigation bar
**Props**:
```typescript
interface NavBarProps {
  user?: User;
  currentPage?: string;
  onMenuClick?: () => void;
}
```
**Features**:
- Sticky positioning
- Mobile hamburger menu
- User profile dropdown
- Active page highlighting

#### MobileNav
**Purpose**: Bottom navigation for mobile
**Props**:
```typescript
interface MobileNavProps {
  currentPage: string;
  items: NavItem[];
}
```
**Features**:
- Fixed bottom positioning
- Icon-based navigation
- Active state indicators

---

### 3. Data Display Components

#### StockCard
**Purpose**: Display stock information with AI sentiment
**Props**:
```typescript
interface StockCardProps {
  symbol: string;
  companyName: string;
  currentPrice: number;
  change: number;
  changePercent: number;
  aiSentiment: 'BUY' | 'SELL' | 'HOLD';
  confidence: number;
  onClick?: () => void;
  variant?: 'default' | 'compact' | 'detailed';
}
```
**States**:
- Default: Full information display
- Compact: Minimal mobile view
- Detailed: Expanded with additional metrics
- Loading: Skeleton state
- Error: Failed to load state

#### ReportCard
**Purpose**: AI analysis report preview
**Props**:
```typescript
interface ReportCardProps {
  reportId: string;
  stock: StockInfo;
  date: Date;
  summary: string;
  sentiment: 'BULLISH' | 'BEARISH' | 'NEUTRAL';
  confidence: number;
  keyFactors: string[];
  onViewFull?: () => void;
}
```
**Features**:
- Expandable summary
- Key factors list
- Confidence indicator
- CTA to full report

#### MetricBar
**Purpose**: Visual representation of metrics
**Props**:
```typescript
interface MetricBarProps {
  label: string;
  value: number;
  max?: number;
  color?: 'green' | 'red' | 'yellow' | 'gray';
  showPercentage?: boolean;
  tooltip?: string;
}
```

---

### 4. Form Components

#### Input
**Purpose**: Text input field with validation
**Props**:
```typescript
interface InputProps extends HTMLInputAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  hint?: string;
  icon?: React.ReactNode;
  size?: 'sm' | 'md' | 'lg';
}
```
**States**:
- Default
- Focus (green border)
- Error (red border)
- Disabled
- Loading

#### Select
**Purpose**: Dropdown selection
**Props**:
```typescript
interface SelectProps {
  label?: string;
  options: Option[];
  value?: string;
  onChange?: (value: string) => void;
  placeholder?: string;
  error?: string;
  disabled?: boolean;
}
```

#### StockSearch
**Purpose**: Autocomplete stock ticker search
**Props**:
```typescript
interface StockSearchProps {
  onSelect: (stock: Stock) => void;
  placeholder?: string;
  popularStocks?: Stock[];
  recentSearches?: string[];
}
```
**Features**:
- Real-time search
- Popular choices
- Recent searches
- Keyboard navigation

#### Toggle
**Purpose**: Boolean toggle switch
**Props**:
```typescript
interface ToggleProps {
  label?: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  disabled?: boolean;
  size?: 'sm' | 'md' | 'lg';
}
```

---

### 5. Button Components

#### Button
**Purpose**: Primary interactive element
**Props**:
```typescript
interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  icon?: React.ReactNode;
  fullWidth?: boolean;
}
```
**Variants**:
- Primary: Green CTA buttons
- Secondary: Dark with border
- Ghost: Transparent with hover
- Danger: Red for destructive actions

#### IconButton
**Purpose**: Icon-only button
**Props**:
```typescript
interface IconButtonProps {
  icon: React.ReactNode;
  onClick?: () => void;
  size?: 'sm' | 'md' | 'lg';
  variant?: 'default' | 'ghost';
  tooltip?: string;
}
```

---

### 6. Feedback Components

#### Alert
**Purpose**: User notifications
**Props**:
```typescript
interface AlertProps {
  type: 'info' | 'success' | 'warning' | 'error';
  title?: string;
  message: string;
  dismissible?: boolean;
  onDismiss?: () => void;
  action?: {
    label: string;
    onClick: () => void;
  };
}
```

#### Toast
**Purpose**: Temporary notifications
**Props**:
```typescript
interface ToastProps {
  message: string;
  type?: 'info' | 'success' | 'warning' | 'error';
  duration?: number;
  position?: 'top' | 'bottom' | 'top-right' | 'bottom-right';
}
```

#### ConfidenceIndicator
**Purpose**: Display AI confidence level
**Props**:
```typescript
interface ConfidenceIndicatorProps {
  value: number; // 0-100
  label?: string;
  showTooltip?: boolean;
  size?: 'sm' | 'md' | 'lg';
}
```
**Features**:
- Progress bar visualization
- Color coding (green >70, yellow 40-70, red <40)
- Disclaimer tooltip

#### LoadingSpinner
**Purpose**: Loading state indicator
**Props**:
```typescript
interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  color?: string;
  fullScreen?: boolean;
  message?: string;
}
```

---

### 7. Modal Components

#### Modal
**Purpose**: Overlay dialog
**Props**:
```typescript
interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  children: React.ReactNode;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  closeOnOverlayClick?: boolean;
}
```

#### StockChangeModal
**Purpose**: Change stock selection
**Props**:
```typescript
interface StockChangeModalProps {
  isOpen: boolean;
  onClose: () => void;
  currentStock: Stock;
  onConfirm: (stock: Stock) => void;
}
```

---

### 8. Chart Components

#### PriceChart
**Purpose**: Stock price visualization
**Props**:
```typescript
interface PriceChartProps {
  data: PricePoint[];
  period: '1D' | '1W' | '1M' | '3M' | '1Y';
  height?: number;
  showVolume?: boolean;
  interactive?: boolean;
}
```
**Library**: Recharts or Lightweight Charts

#### PerformanceChart
**Purpose**: AI model performance tracking
**Props**:
```typescript
interface PerformanceChartProps {
  data: PerformanceData[];
  metric: 'accuracy' | 'returns' | 'success_rate';
  period: string;
}
```

---

### 9. Legal Components

#### Disclaimer
**Purpose**: Legal disclaimer display
**Props**:
```typescript
interface DisclaimerProps {
  variant?: 'full' | 'compact' | 'inline';
  dismissible?: boolean;
  onDismiss?: () => void;
}
```
**Variants**:
- Full: Complete legal text
- Compact: Brief disclaimer
- Inline: Single line italic text

#### LegalBanner
**Purpose**: Top-of-page legal notice
**Props**:
```typescript
interface LegalBannerProps {
  show: boolean;
  onAccept?: () => void;
  onLearnMore?: () => void;
}
```

---

### 10. Email Components

#### EmailTemplate
**Purpose**: HTML email template
**Props**:
```typescript
interface EmailTemplateProps {
  recipientName: string;
  stock: StockInfo;
  report: AIReport;
  unsubscribeUrl: string;
}
```
**Features**:
- Dark theme
- Mobile responsive
- Plain text fallback

---

## Component States

### Loading States
All data-fetching components support:
- Skeleton loaders
- Shimmer effects
- Progressive loading

### Error States
All components handle:
- Network errors
- Invalid data
- Timeout errors
- Retry mechanisms

### Empty States
Components display helpful messages when:
- No data available
- Search returns no results
- First-time user state

---

## Accessibility

### Keyboard Navigation
- All interactive elements keyboard accessible
- Tab order follows visual hierarchy
- Escape key closes modals
- Arrow keys for dropdowns

### Screen Reader Support
- Semantic HTML
- ARIA labels
- Live regions for updates
- Form validation announcements

### Focus Management
- Visible focus indicators
- Focus trap in modals
- Focus restoration
- Skip links

---

## Animation Specifications

### Transitions
```typescript
const transitions = {
  fast: '200ms',
  normal: '300ms',
  slow: '500ms',
};
```

### Easing Functions
```typescript
const easing = {
  default: 'cubic-bezier(0.4, 0, 0.2, 1)',
  out: 'cubic-bezier(0, 0, 0.2, 1)',
  in: 'cubic-bezier(0.4, 0, 1, 1)',
};
```

---

## Responsive Behavior

### Breakpoints
```typescript
const breakpoints = {
  sm: '640px',   // Mobile landscape
  md: '768px',   // Tablet
  lg: '1024px',  // Desktop
  xl: '1280px',  // Large desktop
  '2xl': '1536px' // Extra large
};
```

### Component Adaptations
- **Cards**: Stack on mobile, grid on desktop
- **Navigation**: Bottom nav on mobile, top nav on desktop
- **Modals**: Full screen on mobile, centered on desktop
- **Tables**: Horizontal scroll on mobile
- **Forms**: Full width on mobile, constrained on desktop

---

## Testing Specifications

### Unit Tests
Each component requires:
- Render tests
- Props validation
- Event handler tests
- Accessibility tests

### Integration Tests
- Form submission flows
- Navigation flows
- Modal interactions
- Data loading scenarios

### Visual Regression
- Storybook snapshots
- Cross-browser testing
- Responsive testing
- Dark mode testing

---

## Performance Guidelines

### Bundle Size Targets
- Core components: <50KB
- Chart components: <100KB
- Total component library: <200KB

### Optimization Strategies
- Tree shaking
- Code splitting
- Lazy loading
- Memoization
- Virtual scrolling for lists

---

## Usage Examples

### Basic StockCard
```tsx
<StockCard
  symbol="NVDA"
  companyName="NVIDIA Corporation"
  currentPrice={482.37}
  change={12.45}
  changePercent={2.65}
  aiSentiment="BUY"
  confidence={87}
  onClick={() => router.push('/report/nvda')}
/>
```

### Form with Validation
```tsx
<form onSubmit={handleSubmit}>
  <Input
    label="Email"
    type="email"
    value={email}
    onChange={(e) => setEmail(e.target.value)}
    error={errors.email}
    required
  />
  <Button type="submit" loading={isSubmitting}>
    Sign In
  </Button>
</form>
```

### Modal with Stock Search
```tsx
<Modal isOpen={isOpen} onClose={handleClose} title="Change Stock">
  <StockSearch
    onSelect={(stock) => {
      setSelectedStock(stock);
      handleClose();
    }}
    popularStocks={popularStocks}
  />
</Modal>
```

---

This component library provides a complete, production-ready set of React components for Zorro Daily, with TypeScript support and Tailwind CSS styling.