#!/usr/bin/env node
/**
 * GrubShelf × HyperFrames — Generative Scene Variation
 *
 * Given a brief (string), emits 2–3 on-brand HyperFrames composition HTML files
 * to ./output-scenes/, each using a different GrubShelf scene archetype.
 *
 * Usage:
 *   node generate-scenes.js "Feature spotlight: pantry expiry tracking"
 *   node generate-scenes.js "Onboarding: first pantry scan"
 *   node generate-scenes.js "Marketing hero: grubshelf reduces food waste"
 *
 * Works without a running HyperFrames install — outputs valid composition HTML
 * that can be passed to `npx hyperframes validate` then `npx hyperframes render`.
 *
 * Requires: Node 18+ (uses built-in fetch for optional LLM enhancement).
 * No external dependencies needed for the base generator.
 */

import { writeFileSync, mkdirSync, readFileSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const OUT_DIR = join(__dirname, '../scenes');

// ─── Token reference (sourced from frame.md / GrubShelf Design System) ────────

const T = {
  // colors
  teal900:    '#04342C',
  teal800:    '#085041',
  teal600:    '#0F6E56',
  teal500:    '#1D9E75',
  teal300:    '#5DCAA5',
  teal50:     '#E1F5EE',
  tealDeep:   '#021F1A',
  amber500:   '#E8A020',
  amber400:   '#F0B442',
  amber100:   '#FAEEDA',
  amber900:   '#412402',
  neutral900: '#1A1A18',
  neutral700: '#444441',
  neutral600: '#5F5E5A',
  neutral400: '#B4B2A9',
  neutral100: '#F2F0EA',
  neutral50:  '#F7F5F0',
  white:      '#FFFFFF',
  textOnDark: '#F2EFEA',
  danger:     '#E24B4A',
  success:    '#1D9E75',
  warning:    '#E8A020',
  // fonts
  fontDisplay: "'Outfit', system-ui, sans-serif",
  fontSans:    "'Inter', system-ui, -apple-system, sans-serif",
  fontMono:    "'IBM Plex Mono', ui-monospace, monospace",
  fontHand:    "'Patrick Hand', 'Outfit', cursive",
  // spacing
  spaceScreen: '16px',
  spaceSection: '24px',
  spaceRow: '12px',
  spaceSm: '8px',
  // radii
  radiusCard: '16px',
  radiusButton: '12px',
  radiusBadge: '8px',
  radiusPill: '999px',
  radiusHero: '24px',
  // shadows
  shadowCard: '0 2px 4px rgba(0,0,0,0.08)',
  shadowElevated: '0 6px 14px rgba(0,0,0,0.06)',
  shadowSelected: '0 8px 16px rgba(29,158,117,0.12)',
  // motion
  easeStandard: 'cubic-bezier(0.22, 1, 0.36, 1)',
  durGlide: '650ms',
  durSnap: '240ms',
  durHush: '700ms',
  stagger: '100ms',
};

// ─── Scene archetype definitions ──────────────────────────────────────────────

/**
 * Each archetype defines the palette + structural choices for a scene.
 * The generator picks 2–3 based on brief keywords.
 */
const ARCHETYPES = {
  'hero-dark': {
    name: 'Marketing Hero (Teal-Deep)',
    description: 'Deep teal background, amber CTA, inverse text. For openers and marketing hero frames.',
    bg: T.teal900,
    surface: 'rgba(255,255,255,0.07)',
    headline: T.textOnDark,
    subhead: T.teal50,
    body: 'rgba(242,239,234,0.75)',
    ctaFill: T.amber500,
    ctaText: T.amber900,
    accent: T.teal300,
    accentLine: T.teal600,
    labelColor: T.teal50,
    fontHeadline: T.fontDisplay,
    fontBody: T.fontSans,
    fontLabel: T.fontMono,
  },
  'product-light': {
    name: 'Product / App (Light)',
    description: 'Warm off-white canvas, teal CTA, cards with hairline borders. For product feature demos.',
    bg: T.neutral50,
    surface: T.white,
    headline: T.neutral900,
    subhead: T.neutral700,
    body: T.neutral600,
    ctaFill: T.teal800,
    ctaText: T.white,
    accent: T.teal500,
    accentLine: T.teal800,
    labelColor: T.neutral600,
    fontHeadline: T.fontSans,
    fontBody: T.fontSans,
    fontLabel: T.fontMono,
  },
  'warm-cream': {
    name: 'Warm Marketing (Cream)',
    description: 'Amber-100 room tone, deep teal headline, amber geometric accents. For benefit-led marketing.',
    bg: T.amber100,
    surface: T.white,
    headline: T.teal900,
    subhead: T.neutral700,
    body: T.neutral700,
    ctaFill: T.amber500,
    ctaText: T.amber900,
    accent: T.amber500,
    accentLine: T.amber400,
    labelColor: T.teal600,
    fontHeadline: T.fontDisplay,
    fontBody: T.fontSans,
    fontLabel: T.fontMono,
  },
};

// ─── Brief → archetype selection ─────────────────────────────────────────────

function selectArchetypes(brief) {
  const b = brief.toLowerCase();
  const all = Object.keys(ARCHETYPES);

  // Keyword heuristics
  const marketingKeywords = ['marketing', 'hero', 'launch', 'ad', 'campaign', 'promo', 'announce', 'feature'];
  const productKeywords = ['feature', 'demo', 'walkthrough', 'how it works', 'onboarding', 'tutorial', 'app'];
  const benefitKeywords = ['reduce', 'waste', 'save', 'benefit', 'why', 'because', 'result', 'outcome'];

  const scores = {
    'hero-dark':      marketingKeywords.filter(k => b.includes(k)).length * 2 + (b.includes('hero') ? 3 : 0),
    'product-light':  productKeywords.filter(k => b.includes(k)).length * 2,
    'warm-cream':     benefitKeywords.filter(k => b.includes(k)).length * 2,
  };

  // Always return ≥2 archetypes. Sort by score desc, take top 2–3.
  const ranked = all.sort((a, b) => (scores[b] || 0) - (scores[a] || 0));

  // If top two are tied at 0, return all three
  if (scores[ranked[0]] === 0) return ranked; // all 3
  // Otherwise return top 2 (or 3 if third score > 0)
  const result = ranked.slice(0, 2);
  if (scores[ranked[2]] > 0) result.push(ranked[2]);
  return result;
}

// ─── Content extraction from brief ──────────────────────────────────────────

function parseBrief(brief) {
  // Extract a headline, subhead and CTA from the brief
  // Split on ":" for explicit section/title patterns
  const colonIdx = brief.indexOf(':');
  let section = '';
  let topic = brief;
  if (colonIdx > -1) {
    section = brief.slice(0, colonIdx).trim();
    topic = brief.slice(colonIdx + 1).trim();
  }

  // Generate 2–3 content options based on the topic
  const topicWords = topic.replace(/[^a-zA-Z0-9\s]/g, '').trim();
  const headline = section
    ? `${capitalize(section)}`
    : capitalize(topicWords.length > 40 ? topicWords.slice(0, 40) + '…' : topicWords);

  const subheadlines = [
    `grubshelf keeps your pantry fresh.`,
    `see what you have. use what you bought.`,
    `less waste. more meals. every week.`,
  ];

  const ctas = ['get started', 'try grubshelf', 'see how it works', 'add your pantry'];

  return {
    headline,
    topic,
    section,
    subheadOptions: subheadlines,
    ctaOptions: ctas,
  };
}

function capitalize(s) {
  return s.charAt(0).toUpperCase() + s.slice(1);
}

// ─── HTML composition builders ──────────────────────────────────────────────

/**
 * Generates a HyperFrames-compatible composition HTML file.
 * The composition uses data-frame-* attributes for timing + animation,
 * and GrubShelf CSS custom properties for all visual values.
 */
function buildComposition({ archetype, archetypeName, brief, variant, content }) {
  const { headline, topic, subheadOptions, ctaOptions } = content;
  const a = ARCHETYPES[archetype];

  // Pick content variant (0–2) based on variant index
  const subhead = subheadOptions[variant % subheadOptions.length];
  const cta = ctaOptions[variant % ctaOptions.length];

  // Unique timing: each variant uses slightly different stagger offsets
  const staggerBase = 80 + variant * 20;
  const glideDelay = variant * 80;

  return `<!DOCTYPE html>
<!--
  GrubShelf × HyperFrames — Scene Composition
  Archetype : ${archetypeName} (${archetype})
  Brief     : ${brief}
  Variant   : ${variant + 1}
  Generated : ${new Date().toISOString()}

  USAGE:
    npx hyperframes validate ${archetypeName.toLowerCase().replace(/\s+/g, '-')}-v${variant + 1}.html
    npx hyperframes render  ${archetypeName.toLowerCase().replace(/\s+/g, '-')}-v${variant + 1}.html

  DESIGN TOKENS: frame.md
  All --gs-* variables come from ../design-system/styles.css
-->
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <!--
    HyperFrames meta — these attributes are read by the renderer:
      data-frame-fps     : target frame rate
      data-frame-width   : output width (px)
      data-frame-height  : output height (px)
      data-frame-bg      : fallback background color
  -->
  <div
    id="hyperframes-meta"
    data-frame-fps="60"
    data-frame-width="1920"
    data-frame-height="1080"
    data-frame-bg="${a.bg}"
    data-frame-duration="4500"
    style="display:none"
  ></div>

  <!-- GrubShelf design system tokens -->
  <link rel="stylesheet" href="../design-system/styles.css">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Patrick+Hand&display=swap" rel="stylesheet">

  <style>
    /* ── Reset & canvas ── */
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    html, body {
      width: 1920px;
      height: 1080px;
      overflow: hidden;
      background: ${a.bg};
      font-family: ${a.fontBody};
      -webkit-font-smoothing: antialiased;
      text-rendering: optimizeLegibility;
    }

    /* ── Scene root ── */
    .scene {
      position: relative;
      width: 1920px;
      height: 1080px;
      background: ${a.bg};
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }

    /* ── Decorative geometry (brand-specific) ── */
    .geo-ring {
      position: absolute;
      border-radius: 50%;
      border: 2px solid ${a.accent};
      opacity: 0.18;
      pointer-events: none;
    }
    .geo-bar {
      position: absolute;
      background: ${a.accentLine};
      opacity: 0.22;
      border-radius: 999px;
      pointer-events: none;
    }

    /* ── Content column ── */
    .content {
      position: relative;
      z-index: 10;
      max-width: 820px;
      padding: 0 48px;
      display: flex;
      flex-direction: column;
      gap: 28px;
    }

    /* ── Eyebrow / label ── */
    .eyebrow {
      font-family: ${a.fontLabel};
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 3px;
      text-transform: uppercase;
      color: ${a.accent};
    }

    /* ── Headline ── */
    .headline {
      font-family: ${a.fontHeadline};
      font-size: 72px;
      font-weight: 700;
      line-height: 1.05;
      letter-spacing: -1.5px;
      color: ${a.headline};
    }
    .headline .accent-word {
      color: ${archetype === 'product-light' ? a.accent : a.ctaFill};
    }

    /* ── Subhead ── */
    .subhead {
      font-family: ${a.fontBody};
      font-size: 24px;
      font-weight: 400;
      line-height: 1.55;
      color: ${a.subhead};
      max-width: 580px;
    }

    /* ── CTA row ── */
    .cta-row {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-top: 8px;
    }
    .btn-primary {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: ${a.ctaFill};
      color: ${a.ctaText};
      font-family: ${a.fontBody};
      font-size: 17px;
      font-weight: 600;
      letter-spacing: -0.01em;
      padding: 16px 32px;
      border-radius: 12px;
      border: none;
      cursor: pointer;
      white-space: nowrap;
    }
    .btn-ghost {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: transparent;
      color: ${a.headline};
      font-family: ${a.fontBody};
      font-size: 16px;
      font-weight: 500;
      opacity: 0.7;
    }

    /* ── Right panel — product mockup ── */
    .panel {
      position: absolute;
      right: 120px;
      top: 50%;
      transform: translateY(-50%);
      width: 380px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      z-index: 10;
    }

    /* ── PantryCard clone (token-matched) ── */
    .pantry-card {
      background: ${a.surface};
      border: 1px solid rgba(${archetype === 'hero-dark' ? '255,255,255,0.10' : '26,26,24,0.10'});
      border-radius: 16px;
      padding: 16px;
      display: flex;
      align-items: center;
      gap: 12px;
      box-shadow: ${a.bg === T.teal900 ? '0 4px 12px rgba(0,0,0,0.35)' : T.shadowCard};
    }
    .pantry-card .emoji-tile {
      width: 40px;
      height: 40px;
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 22px;
      flex-shrink: 0;
    }
    .pantry-card .item-name {
      font-family: ${a.fontBody};
      font-size: 16px;
      font-weight: 600;
      color: ${archetype === 'hero-dark' ? T.textOnDark : a.headline};
      line-height: 1.2;
    }
    .pantry-card .item-meta {
      font-family: ${a.fontBody};
      font-size: 13px;
      color: ${archetype === 'hero-dark' ? 'rgba(242,239,234,0.6)' : a.body};
      margin-top: 3px;
    }
    .pantry-card .badge {
      margin-left: auto;
      flex-shrink: 0;
      padding: 4px 10px;
      border-radius: 999px;
      font-family: ${a.fontMono};
      font-size: 11px;
      font-weight: 600;
      letter-spacing: 0.8px;
      text-transform: uppercase;
    }
    .badge-good     { background: rgba(29,158,117,0.15); color: #1D9E75; }
    .badge-expiring { background: rgba(232,160,32,0.18); color: #BA7517; }
    .badge-expired  { background: rgba(226,75,74,0.14); color: #E24B4A; }

    /* ── MetricTile row ── */
    .metric-row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
    }
    .metric-tile {
      background: ${a.surface};
      border: 1px solid rgba(${archetype === 'hero-dark' ? '255,255,255,0.10' : '26,26,24,0.08'});
      border-radius: 16px;
      padding: 14px 12px;
      display: flex;
      flex-direction: column;
      gap: 4px;
      box-shadow: ${archetype === 'hero-dark' ? '0 4px 12px rgba(0,0,0,0.35)' : T.shadowCard};
    }
    .metric-tile.selected {
      border-color: ${T.teal500};
      box-shadow: 0 8px 16px rgba(29,158,117,0.18);
    }
    .metric-val {
      font-family: ${a.fontLabel};
      font-size: 24px;
      font-weight: 700;
      color: ${archetype === 'hero-dark' ? T.textOnDark : a.headline};
      letter-spacing: -0.5px;
    }
    .metric-label {
      font-family: ${a.fontLabel};
      font-size: 10px;
      font-weight: 600;
      letter-spacing: 1.4px;
      text-transform: uppercase;
      color: ${archetype === 'hero-dark' ? 'rgba(242,239,234,0.55)' : a.labelColor};
    }

    /* ── Wordmark ── */
    .wordmark {
      position: absolute;
      top: 52px;
      left: 72px;
      font-family: ${a.fontHeadline};
      font-size: 22px;
      font-weight: 700;
      letter-spacing: -0.6px;
      color: ${a.accent};
      z-index: 20;
    }
    .wordmark .dot {
      color: ${a.headline};
      opacity: 0.55;
    }

    /* ── HyperFrames animation classes ── */
    /* Used via data-frame-in attributes — GSAP/WAAPI will pick these up */
    [data-frame-in] { opacity: 0; }
  </style>
</head>
<body>
<div class="scene" id="scene-root">

  <!-- ── Wordmark ── -->
  <div
    class="wordmark"
    data-frame-in="fade"
    data-frame-start="0"
    data-frame-duration="400"
    data-frame-easing="cubicBezier(0.22,1,0.36,1)"
  >grubshelf<span class="dot">.</span></div>

  <!-- ── Decorative geometry ── -->
  <div class="geo-ring" style="width:640px;height:640px;right:-180px;top:-140px;"></div>
  <div class="geo-ring" style="width:320px;height:320px;right:60px;bottom:-80px;border-color:${a.ctaFill};opacity:0.12;"></div>
  <div class="geo-bar"  style="width:4px;height:240px;left:50px;top:180px;background:${a.accent};opacity:0.28;"></div>
  <div class="geo-bar"  style="width:60px;height:3px;bottom:120px;right:480px;background:${a.ctaFill};opacity:0.35;"></div>

  <!-- ── Left: Content ── -->
  <div class="content">

    <!-- Eyebrow label -->
    <div
      class="eyebrow"
      data-frame-in="slide-up"
      data-frame-start="${glideDelay}"
      data-frame-duration="500"
      data-frame-from="translateY(12px)"
      data-frame-opacity-from="0"
      data-frame-easing="cubicBezier(0.22,1,0.36,1)"
    >${content.section ? content.section.toUpperCase() : 'GRUBSHELF'}</div>

    <!-- Headline -->
    <h1
      class="headline"
      data-frame-in="slide-up"
      data-frame-start="${glideDelay + staggerBase}"
      data-frame-duration="650"
      data-frame-from="translateY(20px)"
      data-frame-opacity-from="0"
      data-frame-easing="cubicBezier(0.22,1,0.36,1)"
    >${buildHeadline(headline, topic, archetype)}</h1>

    <!-- Subhead -->
    <p
      class="subhead"
      data-frame-in="slide-up"
      data-frame-start="${glideDelay + staggerBase * 2}"
      data-frame-duration="650"
      data-frame-from="translateY(16px)"
      data-frame-opacity-from="0"
      data-frame-easing="cubicBezier(0.22,1,0.36,1)"
    >${subhead}</p>

    <!-- CTA row -->
    <div
      class="cta-row"
      data-frame-in="slide-up"
      data-frame-start="${glideDelay + staggerBase * 3}"
      data-frame-duration="500"
      data-frame-from="translateY(12px)"
      data-frame-opacity-from="0"
      data-frame-easing="cubicBezier(0.22,1,0.36,1)"
    >
      <button class="btn-primary">${cta} →</button>
      <span class="btn-ghost">see how it works</span>
    </div>

  </div>

  <!-- ── Right: Product panel ── -->
  <div class="panel">

    <!-- MetricTile row (Glide in, staggered) -->
    <div class="metric-row">
      ${buildMetricTile('47', 'Items tracked', 'selected', glideDelay + staggerBase * 2, staggerBase * 0, a)}
      ${buildMetricTile('3', 'Expiring soon', '', glideDelay + staggerBase * 2, staggerBase * 1, a)}
      ${buildMetricTile('$12', 'Saved this week', '', glideDelay + staggerBase * 2, staggerBase * 2, a)}
    </div>

    <!-- PantryCard items (Hush reveal, staggered) -->
    ${buildPantryCard('🥚', 'Free-range eggs', '12 · exp 3 days', 'expiring', glideDelay + staggerBase * 3, staggerBase * 0)}
    ${buildPantryCard('🥛', 'Organic whole milk', '1.5 L · exp 6 days', 'good', glideDelay + staggerBase * 3, staggerBase * 1)}
    ${buildPantryCard('🥬', 'Baby spinach', '120 g · exp yesterday', 'expired', glideDelay + staggerBase * 3, staggerBase * 2)}

  </div>

</div>

<!--
  ── HyperFrames adapter hint ────────────────────────────────────────────────
  This composition targets the GSAP adapter (bundled with HyperFrames).
  data-frame-in values:
    "slide-up"  → translateY from → 0, opacity 0 → 1  (Glide archetype)
    "fade"      → opacity 0 → 1                        (Snap archetype)
    "hush"      → translateY(8px) → 0, opacity 0 → 1  (Hush archetype)

  All timings are in milliseconds.
  Install skill: npx skills add heygen-com/hyperframes --all
  Validate:  npx hyperframes validate <file>
  Render:    npx hyperframes render   <file>
-->
</body>
</html>`;
}

function buildHeadline(headline, topic, archetype) {
  // Wrap the last keyword in an accent span on marketing archetypes
  if (archetype === 'product-light') return headline;
  const words = headline.split(' ');
  if (words.length < 2) return headline;
  const last = words.pop();
  return `${words.join(' ')} <span class="accent-word">${last}</span>`;
}

function buildMetricTile(val, label, extraClass, baseStart, staggerOffset, a) {
  return `<div
      class="metric-tile ${extraClass}"
      data-frame-in="slide-up"
      data-frame-start="${baseStart + staggerOffset}"
      data-frame-duration="650"
      data-frame-from="translateY(14px)"
      data-frame-opacity-from="0"
      data-frame-easing="cubicBezier(0.22,1,0.36,1)"
    >
      <div class="metric-val">${val}</div>
      <div class="metric-label">${label}</div>
    </div>`;
}

function buildPantryCard(emoji, name, meta, status, baseStart, staggerOffset) {
  const badgeClass = { good: 'badge-good', expiring: 'badge-expiring', expired: 'badge-expired' }[status] || 'badge-good';
  const badgeLabel = { good: 'Good', expiring: 'Soon', expired: 'Expired' }[status] || status;
  return `<div
      class="pantry-card"
      data-frame-in="hush"
      data-frame-start="${baseStart + staggerOffset}"
      data-frame-duration="700"
      data-frame-from="translateY(8px)"
      data-frame-opacity-from="0"
      data-frame-easing="cubicBezier(0.22,1,0.36,1)"
    >
      <div class="emoji-tile" style="background:rgba(29,158,117,0.12)">${emoji}</div>
      <div style="flex:1;min-width:0">
        <div class="item-name">${name}</div>
        <div class="item-meta">${meta}</div>
      </div>
      <span class="badge ${badgeClass}">${badgeLabel}</span>
    </div>`;
}

// ─── Main ────────────────────────────────────────────────────────────────────

function main() {
  const brief = process.argv.slice(2).join(' ') || 'Feature spotlight: pantry expiry tracking';

  console.log(`\n🥗 GrubShelf × HyperFrames — Generative Scene Variation`);
  console.log(`   Brief: "${brief}"\n`);

  mkdirSync(OUT_DIR, { recursive: true });

  const selectedArchetypes = selectArchetypes(brief);
  const content = parseBrief(brief);

  console.log(`   Selected archetypes: ${selectedArchetypes.join(', ')}`);
  console.log(`   Generating ${selectedArchetypes.length} scene variant(s)...\n`);

  const outputFiles = [];

  selectedArchetypes.forEach((archetype, i) => {
    const a = ARCHETYPES[archetype];
    const filename = `scene-v${i + 1}-${archetype}.html`;
    const outPath = join(OUT_DIR, filename);

    const html = buildComposition({
      archetype,
      archetypeName: a.name,
      brief,
      variant: i,
      content,
    });

    writeFileSync(outPath, html, 'utf8');
    outputFiles.push({ filename, archetype, name: a.name, description: a.description });

    console.log(`   ✅ ${filename}`);
    console.log(`      ${a.name}`);
    console.log(`      ${a.description}\n`);
  });

  // Write a manifest of what was generated
  const manifestPath = join(OUT_DIR, 'manifest.json');
  writeFileSync(manifestPath, JSON.stringify({
    brief,
    generated: new Date().toISOString(),
    scenes: outputFiles,
    validateCmd: outputFiles.map(f => `npx hyperframes validate output-scenes/${f.filename}`).join('\n'),
    renderCmd: outputFiles.map(f => `npx hyperframes render output-scenes/${f.filename}`).join('\n'),
  }, null, 2), 'utf8');

  console.log(`   📋 Manifest: output-scenes/manifest.json`);
  console.log(`\n   Next steps:`);
  console.log(`   1. Copy DESIGN.md + frame.md to your hyperframes repo root`);
  console.log(`   2. Run: npx hyperframes validate output-scenes/scene-v1-*.html`);
  console.log(`   3. Run: npx hyperframes render   output-scenes/scene-v1-*.html`);
  console.log(`   4. Compare renders and pick a direction to iterate on.\n`);
}

main();
