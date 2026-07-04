# SyncTask UI/UX Guidelines & Rules

**Date:** February 5, 2026  
**Author:** Cursor AI Agent  
**Project:** SyncTask - Collaborative Workflow Management SaaS Platform  
**Category:** Design System & Implementation Rules

## Executive Summary

This document establishes the definitive UI/UX guidelines for the SyncTask platform. All development, design, and quality assurance teams must adhere to these rules to maintain consistency, accessibility, and professional quality across all user-facing interfaces.

## Language & Localization Rules

### Bidirectional Text (Bidirectional Layout) Support

**CRITICAL RULE:**
> All Hebrew interface screens must support full RTL layout, EXCEPT for the API logs dashboard and code view screens which remain LTR.

#### RTL Implementation Requirements

**Screens requiring full RTL support:**
- Dashboard and home screens
- Task management views
- User profile settings
- Organization administration panels
- Collaboration features (comments, mentions)
- Notification center
- Help and documentation pages

**Screens maintaining LTR layout (Hebrew users see LTR):**
- API logs dashboard (`/dashboard/api-logs`)
- Code view screens (`/code-viewer`, `/diffs`)
- Terminal/console output windows
- Database query results viewer
- Raw JSON editors

#### RTL Technical Implementation

- **CSS Direction Property:** Apply `direction: rtl` and `text-align: right` to container elements
- **Margin/Padding Adjustment:** Use CSS logical properties (`margin-inline-start`, `margin-inline-end`) or SCSS mixins for automatic mirroring
- **Icon Positioning:** Horizontally flip certain directional icons (chevrons, arrows) but NOT workflow direction indicators
- **Input Fields:** RTL support via `:dir(rtl)` CSS pseudo-class
- **Dialog Positioning:** Anchor dialogs relative to viewport edges, accounting for RTL mirror

#### Testing Criteria for RTL

- Hebrew text displays correctly without truncation
- Form inputs accept Hebrew characters with proper rendering
- Navigation menus reflect proper RTL hierarchy
- Date pickers show Hebrew calendars (when applicable)
- Copy-paste functionality preserves text direction

### Supported Languages

- **Primary:** English (LTR)
- **Secondary:** Hebrew (RTL with exceptions noted above)
- **Future:** Spanish (LTR)

## Spacing & Layout System

### Core Padding Rules

**Consistent padding ensures visual harmony and usability across the platform.**

#### Padding Scale

| Scale | Value | Usage |
|-------|-------|-------|
| 2xs | 4px | Micro spacing (icon-to-text gap) |
| xs | 8px | Small components, icon spacing |
| sm | 12px | Form field internal padding |
| md | 16px | **Standard component padding** (DEFAULT) |
| lg | 24px | **Section/container padding** (DEFAULT) |
| xl | 32px | Page margins, major sections |
| 2xl | 48px | Hero sections, large containers |

#### Primary Padding Rules

- **16px:** Standard internal padding for all interactive components
  - Button padding: `12px 16px`
  - Card padding: `16px`
  - Modal content padding: `16px`
  - Form field padding: `8px 16px`

- **24px:** Default container and section padding
  - Page top/bottom margins: `24px`
  - Section spacing between content blocks: `24px`
  - Modal header/footer padding: `24px`
  - Sidebar content area: `24px`

#### Margin Rules

- **Vertical Margins:** Use `24px` between major content sections
- **Horizontal Margins:** Use `16px` between columns in grid layouts
- **Between Form Elements:** `16px` vertical spacing
- **Between Cards:** `16px` in grid layouts, `24px` in list layouts

### Responsive Padding Adjustments

```
Desktop (>1024px):      16px/24px (as defined above)
Tablet (768-1024px):    12px/20px (reduce by 25%)
Mobile (<768px):        8px/16px  (reduce by 50%)
```

## Typography Rules

### Heading Hierarchy

| Level | Font | Size | Weight | Line-height | Margin-bottom |
|-------|------|------|--------|-------------|---------------|
| H1 | Inter | 32px | Bold (700) | 1.25 | 24px |
| H2 | Inter | 24px | Bold (700) | 1.33 | 20px |
| H3 | Inter | 20px | Semibold (600) | 1.4 | 16px |
| H4 | Inter | 16px | Semibold (600) | 1.5 | 12px |
| Body | Inter | 14px | Regular (400) | 1.5 | 0 |
| Caption | Inter | 12px | Regular (400) | 1.4 | 0 |

### Line Length

- **Optimal reading width:** 50-75 characters per line
- **Maximum line length:** 900px for body text blocks
- **Minimum line length:** 280px (mobile viewport)

## Color Usage Guidelines

### Primary Color: Deep Navy (#0A192F)

- **Primary Navigation:** Top bar and sidebar backgrounds
- **Primary Buttons:** Call-to-action buttons
- **Links:** Default hyperlink color with hover state (#051220)
- **Headers:** Page titles and section headers

### Accessibility Contrast

- Deep Navy (#0A192F) text on white background: 15.3:1 contrast ratio ✓ WCAG AAA
- Deep Navy buttons with white text: 15.3:1 contrast ratio ✓ WCAG AAA
- Never use color as the sole indicator of status (pair with icons/text)

### Status Color System

- **Success:** #00C896 (checkmark icon + green)
- **Warning:** #FF9F1C (alert icon + orange)
- **Error:** #E63946 (X icon + red)
- **Info:** #0A7DB3 (info icon + blue)
- **Neutral:** #6B7280 (dash icon + gray)

## Interactive Components

### Button Specifications

**Primary Button (16px/24px padding):**
- Background: Deep Navy (#0A192F)
- Text: White
- Hover: Darker Navy (#051220)
- Disabled: Gray (#D1D5DB) with 50% opacity
- Border-radius: 6px
- Font-weight: Semibold

**Secondary Button:**
- Background: Transparent
- Border: 1px Deep Navy (#0A192F)
- Text: Deep Navy
- Hover: Light Navy background (#F0F4F8)
- Disabled: Gray border with 50% opacity text

### Form Fields (16px padding)

- **Border:** 1px solid #E5E7EB
- **Focus State:** 2px solid Deep Navy (#0A192F), box-shadow: `0 0 0 3px rgba(10, 25, 47, 0.1)`
- **Error State:** 1px solid #E63946 with error message below
- **Placeholder Text:** #9CA3AF (gray), regular weight

### Cards & Containers

- **Border:** 1px solid #E5E7EB
- **Border-radius:** 8px
- **Box-shadow:** `0 1px 3px 0 rgba(0, 0, 0, 0.1)`
- **Hover shadow:** `0 10px 25px rgba(0, 0, 0, 0.15)`
- **Padding:** 16px standard, 24px for featured content

## Responsive Design Requirements

### Breakpoints (Mobile-First)

- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** 1024px - 1440px
- **Large Desktop:** > 1440px

### Touch Targets

- **Minimum size:** 44px × 44px for interactive elements on mobile
- **Spacing between targets:** Minimum 8px
- **Button minimum height:** 40px on mobile, 36px on desktop

### Grid System

- **Desktop:** 12-column grid with 20px gap
- **Tablet:** 8-column grid with 16px gap
- **Mobile:** Single column with 12px gap

## Animation & Motion

- **Duration:** 200ms for UI state changes, 300ms for page transitions
- **Easing:** cubic-bezier(0.4, 0, 0.2, 1) for standard animations
- **Reduce Motion:** Respect `prefers-reduced-motion` media query (no animations if enabled)
- **Loading States:** Use spinner (24px) centered with 16px margin spacing

## Accessibility Requirements

### WCAG 2.1 Level AA Compliance

- Minimum color contrast: 4.5:1 for text, 3:1 for UI components
- All images require alt text (max 125 characters, descriptive)
- Form labels must be explicitly associated with inputs
- Keyboard navigation must work on all interactive elements
- Focus indicators must be visible (min 2px border/outline)
- Semantic HTML: Use `<button>`, `<nav>`, `<main>`, `<header>`, `<footer>` appropriately

### Keyboard Navigation

- Tab order follows visual left-to-right, top-to-bottom flow
- Skip links for main content area
- No keyboard traps; focus must be escapable
- Enter key on buttons triggers action, Space key also acceptable

## Consistency & Quality Standards

- All designs must be validated in Figma against this style guide before development
- Code reviews must verify compliance with these guidelines
- Automated accessibility testing (Axe DevTools) must pass before merge
- Visual regression testing for critical user paths

---

**Version:** 2.1  
**Last Updated:** February 5, 2026  
**Review Schedule:** Quarterly  
**Maintained By:** Cursor UI/UX Agent
