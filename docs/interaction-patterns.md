# Interaction Patterns - Zorro Daily

## Overview
Detailed specifications for animations, micro-interactions, and user interaction patterns in Zorro Daily.

---

## Core Interaction Principles

1. **Purposeful Motion**: Every animation serves a functional purpose
2. **Consistent Timing**: Standardized durations for predictable feel
3. **Natural Easing**: Smooth, organic movement patterns
4. **Performance First**: GPU-accelerated, 60fps animations
5. **Accessibility**: Respect prefers-reduced-motion

---

## Animation Timing System

### Duration Scale
```typescript
const durations = {
  instant: '100ms',    // Immediate feedback
  fast: '200ms',       // Quick transitions
  normal: '300ms',     // Standard animations
  slow: '500ms',       // Deliberate movements
  xslow: '700ms',      // Complex transitions
};
```

### Easing Functions
```typescript
const easings = {
  // Standard easing
  default: 'cubic-bezier(0.4, 0, 0.2, 1)',
  
  // Enter animations
  easeOut: 'cubic-bezier(0, 0, 0.2, 1)',
  
  // Exit animations
  easeIn: 'cubic-bezier(0.4, 0, 1, 1)',
  
  // Bounce effect
  bounce: 'cubic-bezier(0.68, -0.55, 0.265, 1.55)',
  
  // Linear
  linear: 'linear',
};
```

---

## Page Transitions

### Route Transitions
```css
/* Page Enter */
@keyframes pageEnter {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Page Exit */
@keyframes pageExit {
  from {
    opacity: 1;
    transform: translateY(0);
  }
  to {
    opacity: 0;
    transform: translateY(-20px);
  }
}

/* Application */
.page-transition-enter {
  animation: pageEnter 300ms ease-out;
}

.page-transition-exit {
  animation: pageExit 200ms ease-in;
}
```

### Tab Switching
```css
/* Tab Content Transition */
.tab-content {
  transition: opacity 200ms ease-out;
}

.tab-content-enter {
  opacity: 0;
  transform: translateX(10px);
}

.tab-content-enter-active {
  opacity: 1;
  transform: translateX(0);
  transition: all 200ms ease-out;
}
```

---

## Component Interactions

### Button Interactions

#### Hover State
```css
.button {
  transition: all 200ms ease-out;
}

.button:hover {
  transform: translateY(-2px) scale(1.02);
  box-shadow: 0 4px 12px rgba(0, 200, 5, 0.2);
}
```

#### Click Feedback
```css
.button:active {
  transform: scale(0.95);
  transition: transform 100ms ease-out;
}
```

#### Loading State
```css
@keyframes buttonLoading {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.button-loading-spinner {
  animation: buttonLoading 1s linear infinite;
}
```

### Card Interactions

#### Hover Effect
```css
.card {
  transition: all 300ms ease-out;
}

.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.3);
  border-color: rgba(0, 200, 5, 0.3);
}
```

#### Click Animation
```css
@keyframes cardClick {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(0.98);
  }
  100% {
    transform: scale(1);
  }
}

.card:active {
  animation: cardClick 200ms ease-out;
}
```

### Form Interactions

#### Input Focus
```css
.input {
  transition: all 200ms ease-out;
}

.input:focus {
  border-color: #00C805;
  box-shadow: 0 0 0 3px rgba(0, 200, 5, 0.1);
}
```

#### Label Float Animation
```css
@keyframes labelFloat {
  from {
    transform: translateY(0);
    font-size: 16px;
    color: #8C8C8C;
  }
  to {
    transform: translateY(-24px);
    font-size: 12px;
    color: #00C805;
  }
}

.input:focus + .label,
.input:not(:placeholder-shown) + .label {
  animation: labelFloat 200ms ease-out forwards;
}
```

#### Error Shake
```css
@keyframes errorShake {
  0%, 100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-8px);
  }
  75% {
    transform: translateX(8px);
  }
}

.input-error {
  animation: errorShake 300ms ease-out;
  border-color: #FF5000;
}
```

---

## Data Updates

### Price Change Animation
```css
@keyframes priceUpdate {
  0% {
    transform: scale(1);
    background-color: transparent;
  }
  50% {
    transform: scale(1.1);
    background-color: rgba(0, 200, 5, 0.1);
  }
  100% {
    transform: scale(1);
    background-color: transparent;
  }
}

.price-update {
  animation: priceUpdate 600ms ease-out;
}
```

### Counter Animation
```javascript
// Number counter animation
function animateCounter(element, start, end, duration) {
  const range = end - start;
  const increment = range / (duration / 16); // 60fps
  let current = start;
  
  const timer = setInterval(() => {
    current += increment;
    if (current >= end) {
      current = end;
      clearInterval(timer);
    }
    element.textContent = current.toFixed(2);
  }, 16);
}
```

### Progress Bar
```css
@keyframes progressFill {
  from {
    width: 0;
  }
  to {
    width: var(--progress-width);
  }
}

.progress-bar {
  animation: progressFill 600ms ease-out forwards;
}
```

---

## Modal Interactions

### Modal Open
```css
/* Backdrop Fade */
@keyframes backdropFade {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

/* Modal Slide */
@keyframes modalSlide {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.modal-backdrop {
  animation: backdropFade 200ms ease-out;
}

.modal-content {
  animation: modalSlide 300ms ease-out;
}
```

### Modal Close
```css
@keyframes modalClose {
  from {
    opacity: 1;
    transform: scale(1);
  }
  to {
    opacity: 0;
    transform: scale(0.95);
  }
}

.modal-content-exit {
  animation: modalClose 200ms ease-in;
}
```

---

## Loading States

### Skeleton Loading
```css
@keyframes shimmer {
  0% {
    background-position: -200% 0;
  }
  100% {
    background-position: 200% 0;
  }
}

.skeleton {
  background: linear-gradient(
    90deg,
    #1A1A1A 25%,
    #2F2F2F 50%,
    #1A1A1A 75%
  );
  background-size: 200% 100%;
  animation: shimmer 2s infinite;
}
```

### Spinner
```css
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.spinner {
  animation: spin 1s linear infinite;
}
```

### Pulse
```css
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.pulse {
  animation: pulse 2s ease-in-out infinite;
}
```

---

## Notifications

### Toast Animation
```css
/* Slide in from right */
@keyframes toastSlideIn {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

/* Slide out to right */
@keyframes toastSlideOut {
  from {
    transform: translateX(0);
    opacity: 1;
  }
  to {
    transform: translateX(100%);
    opacity: 0;
  }
}

.toast-enter {
  animation: toastSlideIn 300ms ease-out;
}

.toast-exit {
  animation: toastSlideOut 200ms ease-in;
}
```

### Alert Attention
```css
@keyframes alertPulse {
  0% {
    box-shadow: 0 0 0 0 rgba(255, 80, 0, 0.7);
  }
  70% {
    box-shadow: 0 0 0 10px rgba(255, 80, 0, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(255, 80, 0, 0);
  }
}

.alert-attention {
  animation: alertPulse 2s infinite;
}
```

---

## Scroll Interactions

### Parallax Scrolling
```javascript
// Parallax effect
window.addEventListener('scroll', () => {
  const scrolled = window.pageYOffset;
  const parallax = document.querySelector('.parallax');
  parallax.style.transform = `translateY(${scrolled * 0.5}px)`;
});
```

### Reveal on Scroll
```css
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.reveal {
  opacity: 0;
}

.reveal.visible {
  animation: fadeInUp 600ms ease-out forwards;
}
```

### Sticky Header
```css
.header {
  transition: all 300ms ease-out;
}

.header.scrolled {
  background: rgba(0, 0, 0, 0.95);
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
}
```

---

## Touch Interactions

### Swipe Gestures
```javascript
// Swipe detection
let touchStartX = 0;
let touchEndX = 0;

element.addEventListener('touchstart', (e) => {
  touchStartX = e.changedTouches[0].screenX;
});

element.addEventListener('touchend', (e) => {
  touchEndX = e.changedTouches[0].screenX;
  handleSwipe();
});

function handleSwipe() {
  if (touchEndX < touchStartX - 50) {
    // Swipe left
    nextSlide();
  }
  if (touchEndX > touchStartX + 50) {
    // Swipe right
    prevSlide();
  }
}
```

### Pull to Refresh
```css
@keyframes pullRotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.pull-to-refresh {
  transform: translateY(var(--pull-distance));
  transition: transform 200ms ease-out;
}

.pull-to-refresh.refreshing {
  animation: pullRotate 1s linear infinite;
}
```

### Long Press
```javascript
// Long press detection
let pressTimer;

element.addEventListener('touchstart', () => {
  pressTimer = setTimeout(() => {
    // Long press action
    showContextMenu();
  }, 500);
});

element.addEventListener('touchend', () => {
  clearTimeout(pressTimer);
});
```

---

## Keyboard Interactions

### Focus Management
```css
/* Focus visible only for keyboard users */
.button:focus-visible {
  outline: 2px solid #00C805;
  outline-offset: 2px;
}

/* Skip animation for keyboard navigation */
.keyboard-user * {
  animation-duration: 0ms !important;
  transition-duration: 0ms !important;
}
```

### Keyboard Shortcuts
```javascript
// Keyboard shortcut handler
document.addEventListener('keydown', (e) => {
  // Cmd/Ctrl + K for search
  if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
    e.preventDefault();
    openSearch();
  }
  
  // Escape to close modal
  if (e.key === 'Escape') {
    closeModal();
  }
  
  // Arrow keys for navigation
  if (e.key === 'ArrowDown') {
    selectNext();
  }
});
```

---

## Accessibility Considerations

### Reduced Motion
```css
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

### Focus Trap
```javascript
// Modal focus trap
function trapFocus(element) {
  const focusableElements = element.querySelectorAll(
    'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
  );
  const firstFocusable = focusableElements[0];
  const lastFocusable = focusableElements[focusableElements.length - 1];
  
  element.addEventListener('keydown', (e) => {
    if (e.key === 'Tab') {
      if (e.shiftKey) {
        if (document.activeElement === firstFocusable) {
          lastFocusable.focus();
          e.preventDefault();
        }
      } else {
        if (document.activeElement === lastFocusable) {
          firstFocusable.focus();
          e.preventDefault();
        }
      }
    }
  });
}
```

### Screen Reader Announcements
```javascript
// Live region updates
function announce(message, priority = 'polite') {
  const announcement = document.createElement('div');
  announcement.setAttribute('aria-live', priority);
  announcement.setAttribute('aria-atomic', 'true');
  announcement.classList.add('sr-only');
  announcement.textContent = message;
  document.body.appendChild(announcement);
  
  setTimeout(() => {
    document.body.removeChild(announcement);
  }, 1000);
}
```

---

## Performance Guidelines

### Animation Optimization
1. Use `transform` and `opacity` only
2. Add `will-change` for frequently animated elements
3. Use CSS animations over JavaScript when possible
4. Batch DOM updates with `requestAnimationFrame`
5. Debounce scroll and resize events

### GPU Acceleration
```css
.gpu-accelerated {
  transform: translateZ(0);
  will-change: transform;
}
```

### Animation Frame Rate
```javascript
// 60fps animation loop
function animate() {
  requestAnimationFrame(animate);
  // Animation logic here
}
```

---

## Testing Interactions

### Interaction Test Cases
1. **Click/Tap**: Immediate visual feedback
2. **Hover**: Desktop-only enhancements
3. **Focus**: Keyboard navigation support
4. **Loading**: Skeleton states for all async operations
5. **Error**: Clear error states and recovery options
6. **Success**: Positive feedback for user actions

### Performance Metrics
- First Input Delay: <100ms
- Animation Frame Rate: 60fps
- Touch Response: <100ms
- Transition Smoothness: No jank

---

This document provides comprehensive interaction pattern specifications for creating a smooth, responsive, and accessible user experience in Zorro Daily.