# GrubShelf — frame.md

HyperFrames token mapping for GrubShelf compositions.
Agents generating or editing compositions MUST read this file.
Source of truth: DESIGN.md (which derives from Brand Guide v2).

---

## How to use

Reference tokens by name inside `data-frame-*` attributes or inline styles within
`.hyperframe` composition HTML files. All CSS custom properties below are defined
in the bundled `styles.css` from the GrubShelf design system.

In headless renders, include:
```html
<link rel="stylesheet" href="path/to/grubshelf-design-system/project/styles.css">
```

---

## Color tokens → frame slots

### Scene backgrounds

| Slot | Use | Token | Value |
|------|-----|-------|-------|
| `background.hero` | Hero / opener scenes on dark teal | `--gs-teal-900` | `#04342C` |
| `background.app` | Light app-style scenes | `--gs-background` | `#F7F5F0` |
| `background.surface` | Card/panel fill inside scenes | `--gs-surface` | `#FFFFFF` |
| `background.sunken` | Inset wells, tinted regions | `--gs-surface-sunken` | `#F2F0EA` |
| `background.deep` | Footer / darkest well | `--gs-teal-deeper` | `#021F1A` |
| `background.cream` | Warm marketing room tone | `--gs-amber-100` | `#FAEEDA` |

### Text

| Slot | Token | Value |
|------|-------|-------|
| `text.primary` | `--gs-text-primary` | `#1A1A18` |
| `text.secondary` | `--gs-text-secondary` | `#5F5E5A` |
| `text.tertiary` | `--gs-text-tertiary` | `#888780` |
| `text.on-dark` | `--gs-text-on-brand` | `#F2EFEA` |
| `text.accent` | `--gs-accent-deep` | `#BA7517` |

### Brand / Action

| Slot | Token | Value | Notes |
|------|-------|-------|-------|
| `brand.primary` | `--gs-brand-primary` | `#085041` | Product CTA, nav active |
| `brand.soft` | `--gs-brand-primary-soft` | `#E1F5EE` | Soft teal wash |
| `brand.accent` | `--gs-accent` | `#E8A020` | Marketing CTA fill (amber) |
| `brand.accent-text` | `--gs-accent-text` | `#412402` | Text on amber fill |
| `brand.teal-mid` | `--gs-teal-600` | `#0F6E56` | Secondary teal accent |

### Status

| Slot | Token | Value |
|------|-------|-------|
| `status.success` | `--gs-success` | `#1D9E75` |
| `status.warning` | `--gs-warning` | `#E8A020` |
| `status.danger` | `--gs-danger` | `#E24B4A` |
| `status.info` | `--gs-info` | `#378ADD` |

---

## Typography tokens → frame slots

### Font families

| Slot | Token | Value | Use for |
|------|-------|-------|---------|
| `font.display` | `--gs-font-display` | `'Outfit', system-ui, sans-serif` | Headlines, hero, wordmark |
| `font.body` | `--gs-font-sans` | `'Inter', system-ui, sans-serif` | All body / UI copy |
| `font.mono` | `--gs-font-mono` | `'IBM Plex Mono', monospace` | Labels, data, eyebrows |
| `font.hand` | `--gs-font-hand` | `'Patrick Hand', cursive` | Grocery item text, scribbled notes ONLY |

### Type scale (px sizes)

| Slot | Size | Line-height | Tracking | Weight | Font |
|------|------|-------------|----------|--------|------|
| `type.display-lg` | 34px | 1.1 | -1.0px | 700 | Outfit |
| `type.display-md` | 30px | 1.15 | -0.8px | 700 | Outfit |
| `type.heading-lg` | 26px | 1.2 | -0.5px | 700 | Inter |
| `type.heading-md` | 22px | 1.25 | -0.3px | 600 | Inter |
| `type.heading-sm` | 18px | 1.3 | 0 | 600 | Inter |
| `type.body-lg` | 18px | 1.6 | — | 400 | Inter |
| `type.body` | 17px | 1.6 | — | 400 | Inter |
| `type.body-sm` | 15px | 1.5 | — | 400 | Inter |
| `type.caption` | 14px | 1.4 | +0.2px | 400 | Inter |
| `type.label` | 13px | — | +1.5px | 500 | IBM Plex Mono (UPPERCASE) |
| `type.overline` | 13px | — | +3.0px | 600 | IBM Plex Mono (UPPERCASE) |
| `type.data-lg` | 22px | — | — | 700 | IBM Plex Mono |
| `type.data` | 16px | — | — | 600 | IBM Plex Mono |
| `type.data-sm` | 14px | — | — | 400 | IBM Plex Mono |

---

## Spacing tokens → frame slots

| Slot | Token | Value |
|------|-------|-------|
| `space.micro` | `--gs-space-micro` | 2px |
| `space.compact` | `--gs-space-compact` | 4px |
| `space.dense` | `--gs-space-dense` | 6px |
| `space.sm` | `--gs-space-sm` | 8px |
| `space.md` | `--gs-space-md` | 10px |
| `space.row` | `--gs-space-row` | 12px |
| `space.screen` | `--gs-space-screen` | 16px |
| `space.section` | `--gs-space-section` | 24px |
| `space.32` | `--gs-space-32` | 32px |
| `space.40` | `--gs-space-40` | 40px |
| `space.64` | `--gs-space-64` | 64px |
| `space.80` | `--gs-space-80` | 80px |

---

## Border radius tokens → frame slots

| Slot | Token | Value | Use for |
|------|-------|-------|---------|
| `radius.badge` | `--gs-radius-badge` | 8px | Status chips |
| `radius.button` | `--gs-radius-button` | 12px | Buttons, inputs |
| `radius.banner` | `--gs-radius-banner` | 14px | Inline strips |
| `radius.card` | `--gs-radius-card` | 16px | Cards, rows |
| `radius.icon` | `--gs-radius-icon` | 10px | Icon tiles |
| `radius.hero` | `--gs-radius-hero` | 24px | Large containers |
| `radius.pill` | `--gs-radius-full` | 999px | Pills, avatars |

---

## Shadow tokens → frame slots

| Slot | Token | Value |
|------|-------|-------|
| `shadow.card` | `--gs-shadow-card` | `0 2px 4px rgba(0,0,0,0.08)` |
| `shadow.pill` | `--gs-shadow-pill` | `0 1px 3px rgba(0,0,0,0.06)` |
| `shadow.elevated` | `--gs-shadow-elevated` | `0 6px 14px rgba(0,0,0,0.06)` |
| `shadow.selected` | `--gs-shadow-selected` | `0 8px 16px rgba(29,158,117,0.12)` |

---

## Motion tokens → frame timing

| Slot | Token | Value | Archetype |
|------|-------|-------|-----------|
| `motion.ease` | `--gs-ease-standard` | `cubic-bezier(0.22, 1, 0.36, 1)` | All animations |
| `motion.glide` | `--gs-dur-glide` | `650ms` | Enter / settle |
| `motion.snap` | `--gs-dur-snap` | `240ms` | Confirm / check |
| `motion.hush` | `--gs-dur-hush` | `700ms` | Scroll reveal |
| `motion.stagger` | `--gs-stagger` | `100ms` | List item delay |

### HyperFrames timing attribute mapping

```html
<!-- Glide: element enters from below and settles -->
<div data-frame-in="glide"
     data-frame-duration="650"
     data-frame-easing="cubicBezier(0.22,1,0.36,1)"
     data-frame-from="translateY(16px)"
     data-frame-opacity-from="0">
  Content
</div>

<!-- Snap: quick confirmation pop -->
<div data-frame-in="snap"
     data-frame-duration="240"
     data-frame-easing="cubicBezier(0.22,1,0.36,1)"
     data-frame-from="scale(0.9)"
     data-frame-opacity-from="0">
  Badge / check
</div>

<!-- Hush: gentle scroll reveal with stagger -->
<div data-frame-in="hush"
     data-frame-duration="700"
     data-frame-easing="cubicBezier(0.22,1,0.36,1)"
     data-frame-from="translateY(8px)"
     data-frame-opacity-from="0"
     data-frame-stagger="100">
  List item
</div>
```

---

## Component inventory

Available GrubShelf components for use in compositions:

```
feedback/
  Badge           — status tag pill (success/warning/danger/info + neutral)
  StatusBadge     — larger status indicator with icon
  Toast           — confirmation / action feedback strip

forms/
  Button          — primary (teal) / secondary / ghost / marketing-amber variants
  FilterChip      — selectable filter pill
  IconButton      — icon-only action target (44px touch min)
  Input           — text field with label + helper
  Stepper         — quantity increment/decrement

navigation/
  TabBar          — 4-tab bottom nav (Home / Pantry / Shop / Expense)

pantry/
  ChecklistRow    — shopping list item with checkbox
  MetricTile      — at-a-glance metric card (selected: teal shadow glow)
  PantryCard      — pantry inventory row with category + expiry
```

---

## Scene archetype palette guide

### Marketing / hero scene (teal-deep)
```
background:  --gs-teal-900  (#04342C)
headline:    --gs-font-display, --gs-text-on-brand (#F2EFEA), display-lg/md
CTA button:  --gs-accent fill (#E8A020), --gs-accent-text (#412402)
accent glow: --gs-teal-300 (#5DCAA5) for geometric shapes / underlines
body text:   --gs-teal-50 (#E1F5EE) at 80% opacity
```

### Product / app scene (light)
```
background:  --gs-background (#F7F5F0)
cards:       --gs-surface (#FFFFFF), --gs-shadow-card, --gs-radius-card
headline:    --gs-font-sans, --gs-text-primary (#1A1A18), heading-lg/md
CTA button:  --gs-brand-primary (#085041), white text
labels:      --gs-font-mono, --gs-text-tertiary, UPPERCASE, tracked
```

### Warm / marketing scene (cream)
```
background:  --gs-amber-100 (#FAEEDA) or --gs-amber-50 (#FDF6EA)
headline:    --gs-font-display, --gs-teal-900 (#04342C), display-lg
accent:      --gs-amber-500 (#E8A020) for rules, underlines, highlights
body:        --gs-neutral-700 (#444441)
```

---

## Rules agents must follow

1. **Never use pure black (#000) or pure white (#FFF) for backgrounds** — use `--gs-background` and `--gs-surface`.
2. **Never swap font roles** — Outfit for display only, Patrick Hand for grocery items/notes only.
3. **Always use `--gs-ease-standard`** — no linear, ease-in-out, or other curves.
4. **Amber is the marketing shout** — use `--gs-accent` for CTAs on hero/marketing scenes; use `--gs-brand-primary` inside product UI.
5. **Keep cards mostly flat** — shadow is opt-in, `--gs-shadow-card` at most unless elevated hero element.
6. **Minimum touch target**: 44px (`--gs-touch-min`) for any interactive element in Studio preview.
7. **Wordmark is always lowercase**: `grubshelf`.
8. **Labels and data values use IBM Plex Mono, UPPERCASE** — never Outfit or Inter for mono slots.
