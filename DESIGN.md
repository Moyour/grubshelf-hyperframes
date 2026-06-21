# GrubShelf Design System — DESIGN.md

Brand and token reference for HyperFrames compositions. All values sourced from
the GrubShelf Design System handoff (Brand Guide v2 / iOS DesignSystem).

---

## Visual Foundations

### Palette Philosophy

Three roles, always in this hierarchy:

| Role | Color | Hex | Usage |
|------|-------|-----|-------|
| Ground | Deep Teal | `#04342C` (`--gs-teal-900`) | Hero fills, darkest scene backgrounds |
| Action — product | Brand Teal | `#085041` (`--gs-brand-primary`) | CTAs, interactive elements, nav active |
| Action — marketing | Amber | `#E8A020` (`--gs-accent`) | The single "shout" CTA on marketing surfaces |
| Room tone | Warm Off-White | `#F7F5F0` (`--gs-background`) | App canvas, light-mode scene background |
| Surface | White | `#FFFFFF` (`--gs-surface`) | Cards, panels, floating elements |

> **Rule:** Deep Teal grounds. Amber shouts. Warm-neutral is the room. Never use pure black or pure grey.

---

## Color Tokens

### Teal Ramp (Brand spine)
```
--gs-teal-deeper: #021F1A   footer / deepest well
--gs-teal-900:    #04342C   hero fills / marketing deep background
--gs-teal-800:    #085041   product primary action (= --gs-brand-primary)
--gs-teal-700:    #0A4D3E
--gs-teal-600:    #0F6E56   mid-teal
--gs-teal-500:    #1D9E75   success / fresh green
--gs-teal-400:    #2AB88A
--gs-teal-300:    #5DCAA5   dark-mode primary action
--gs-teal-200:    #9FE1CB
--gs-teal-100:    #C8EFE0
--gs-teal-50:     #E1F5EE   mint / soft teal wash
```

### Amber Ramp (Energy / action highlight)
```
--gs-amber-900:   #412402   text on amber fills
--gs-amber-800:   #633806
--gs-amber-700:   #854F0B
--gs-amber-600:   #BA7517   readable amber on light bg (= --gs-accent-deep)
--gs-amber-500:   #E8A020   THE amber — marketing CTA fill (= --gs-accent)
--gs-amber-400:   #F0B442
--gs-amber-300:   #FAC775
--gs-amber-200:   #FDDEA0
--gs-amber-100:   #FAEEDA   cream — warm marketing room tone
--gs-amber-50:    #FDF6EA
```

### Neutral Ramp (Warm grey, never pure)
```
--gs-neutral-900: #1A1A18   (= --gs-text-primary)
--gs-neutral-800: #2C2C2A
--gs-neutral-700: #444441
--gs-neutral-600: #5F5E5A   (= --gs-text-secondary)
--gs-neutral-500: #888780   (= --gs-text-tertiary)
--gs-neutral-400: #B4B2A9
--gs-neutral-300: #D3D1C7   (= --gs-border-strong)
--gs-neutral-200: #E8E6DE   (= --gs-border)
--gs-neutral-100: #F2F0EA   (= --gs-surface-sunken)
--gs-neutral-50:  #F7F5F0   (= --gs-background)
--gs-white:       #FFFFFF
```

### Status Hues
```
--gs-success: #1D9E75
--gs-warning: #E8A020
--gs-danger:  #E24B4A
--gs-info:    #378ADD
```

### Semantic Tokens (light mode — always reference these in compositions)
```
--gs-background:        #F7F5F0   scene canvas
--gs-surface:           #FFFFFF   card / panel fill
--gs-surface-sunken:    #F2F0EA   inset wells
--gs-border:            #E8E6DE   hairline
--gs-border-strong:     #D3D1C7
--gs-text-primary:      #1A1A18
--gs-text-secondary:    #5F5E5A
--gs-text-tertiary:     #888780
--gs-text-inverse:      #F2EFEA   text on dark/brand fills
--gs-text-on-brand:     #F2EFEA
--gs-brand-primary:     #085041
--gs-brand-primary-soft:#E1F5EE
--gs-accent:            #E8A020
--gs-accent-text:       #412402
--gs-accent-deep:       #BA7517
```

---

## Typography

Four typefaces, each with a specific role — **do not swap them**.

| Token | Family | Role |
|-------|--------|------|
| `--gs-font-display` | **Outfit** (variable 100–900) | Headlines, hero text, wordmark |
| `--gs-font-sans` | **Inter** (variable 100–900) | All UI / body copy |
| `--gs-font-mono` | **IBM Plex Mono** (400/600/700) | Labels, eyebrows, data, expiry pills — UPPERCASE & tracked |
| `--gs-font-hand` | **Patrick Hand** | Grocery items & scribbled notes ONLY (Google Fonts) |

### Type Scale
```
Display  LG: Outfit  34px / lh 1.1  / track -1.0px / weight 700
Display  MD: Outfit  30px / lh 1.15 / track -0.8px / weight 700
Heading  LG: Inter   26px / lh 1.2  / track -0.5px / weight 700
Heading  MD: Inter   22px / lh 1.25 / track -0.3px / weight 600
Heading  SM: Inter   18px / lh 1.3  / track  0     / weight 600
Body     LG: Inter   18px / lh 1.6
Body       : Inter   17px / lh 1.6
Body     SM: Inter   15px / lh 1.5
Caption    : Inter   14px / lh 1.4  / track +0.2px
Label/Mono : IBM PM  13px           / track +1.5px  / UPPERCASE
Overline   : IBM PM  13px           / track +3.0px  / UPPERCASE
Data     LG: IBM PM  22px
Data       : IBM PM  16px
Data     SM: IBM PM  14px
```

### Weights
```
--gs-weight-regular:  400   body
--gs-weight-medium:   500   label
--gs-weight-semibold: 600   button / lead text
--gs-weight-bold:     700   display headings
```

---

## Spacing Scale

8pt-based with semantic in-betweens.

```
--gs-space-micro:    2px   paired meta lines, tiny insets
--gs-space-compact:  4px   tight label stacks
--gs-space-dense:    6px   dense list rhythm
--gs-space-sm:       8px   secondary stacks
--gs-space-md:      10px   compact controls
--gs-space-row:     12px   default row gap
--gs-space-screen:  16px   screen edge margins / card padding
--gs-space-section: 24px   gap between major sections
--gs-space-32:      32px
--gs-space-40:      40px   breathing room
--gs-space-48:      48px
--gs-space-64:      64px
--gs-space-80:      80px
--gs-touch-min:     44px   min hit target (a11y)
--gs-fab-clearance: 72px   scroll inset under FAB
```

---

## Radii

```
--gs-radius-badge:  8px    status chips, calendar cells
--gs-radius-button: 12px   buttons, inputs
--gs-radius-banner: 14px   inline strips, review CTA
--gs-radius-card:   16px   cards, list rows, sheets
--gs-radius-icon:   10px   icon tiles
--gs-radius-hero:   24px   large containers, summary wells
--gs-radius-full:   999px  pills, avatars, capsules
```

---

## Shadows

Cards are mostly flat. Lift is opt-in and subtle.

```
--gs-shadow-card:     0 2px 4px rgba(0,0,0,0.08)         default card lift
--gs-shadow-pill:     0 1px 3px rgba(0,0,0,0.06)         pills
--gs-shadow-elevated: 0 6px 14px rgba(0,0,0,0.06)        rare hero surface
--gs-shadow-selected: 0 8px 16px rgba(29,158,117,0.12)   selected metric tile
```

---

## Motion

Three named archetypes — **always use the standard easing curve**.

```
--gs-ease-standard: cubic-bezier(0.22, 1, 0.36, 1)   soft start, decisive finish
--gs-dur-glide:     650ms    items entering / settling (Glide archetype)
--gs-dur-snap:      240ms    confirmations, checks, badge pops (Snap archetype)
--gs-dur-hush:      700ms    scroll reveal: opacity + small lift (Hush archetype)
--gs-stagger:       100ms    list item stagger (80–120ms range, use 100ms)
```

### Motion Archetypes
- **Glide** — entering elements settle into position. Use for cards, panels, hero content.
  - `650ms`, `cubic-bezier(0.22, 1, 0.36, 1)`, `translateY(16px) → 0` + `opacity 0 → 1`
- **Snap** — confirms an action. Use for checkmarks, badge state changes, button feedback.
  - `240ms`, `cubic-bezier(0.22, 1, 0.36, 1)`, `scale(0.9) → 1` or `opacity 0 → 1`
- **Hush** — gentle scroll reveal. Use for supporting content, lists.
  - `700ms`, `cubic-bezier(0.22, 1, 0.36, 1)`, `translateY(8px) → 0` + `opacity 0 → 1`, stagger 100ms per item

---

## Components

| Category | Components |
|----------|-----------|
| Feedback | Badge, StatusBadge, Toast |
| Forms | Button, FilterChip, IconButton, Input, Stepper |
| Navigation | TabBar |
| Pantry | ChecklistRow, MetricTile, PantryCard |

### Component usage notes
- **Button**: Primary uses `--gs-brand-primary` fill; on marketing surfaces use `--gs-accent`.
- **Badge / StatusBadge**: Always use `--gs-radius-full` or `--gs-radius-badge`. Use status surface tokens for backgrounds.
- **MetricTile**: Selected state uses `--gs-shadow-selected` (teal-tinted glow).
- **PantryCard**: `--gs-radius-card`, `--gs-shadow-card`, `--gs-surface` background.

---

## Voice

Sharp, helpful, a little wry. Most visible in empty and error states.

- **Do**: Second person. Specific. Small concrete nouns: *cilantro, eggs, the bakery.*
- **Don't**: "Empower · streamline · solution · journey." No `!` in headlines. Wordmark stays lowercase: `grubshelf`.

### Empty/error state examples
- Empty pantry: *"Your pantry's a blank slate. Tap + to add the first thing. Eggs are a great place to start."*
- Network error: *"Couldn't reach the cloud. Your changes are saved here. We'll sync when you're back online."*
- 404: *"This one's not on the shelf. It might've been moved, or never existed."*

---

## Brand Assets

```
assets/brand-logo.png    primary brand logo (two amber shelves, teal & amber jars, deep-teal field)
assets/app-icon.png      app icon mark
assets/google-signin-mark.svg
```

Logo description: Two amber shelves against a deep-teal background, teal and amber jars, deep-teal field. The wordmark is lowercase.

---

## Dark Mode

All semantic tokens flip automatically when `[data-theme="dark"]` is set on the root.
Key dark-mode shifts:
- Background → `#1A1A18`, Surface → `#2C2C2A`
- Brand primary → `#5DCAA5` (lighter teal)
- Accent → `#F0B442` (lighter amber)
- Text primary → `#F2EFEA`

For HyperFrames compositions targeting marketing/video (not product UI), prefer the **light + teal-deep hero** aesthetic (teal-900 background, amber accents, inverse text) rather than the dark-mode palette.
