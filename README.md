# grubshelf-hyperframes

**What this is:** A tool that turns a one-line brief ("Feature spotlight: pantry expiry") into 2–3 branded video scenes for GrubShelf — complete with the right colors, fonts, and animations. The scenes are HTML files that HyperFrames converts to MP4.

---

## What's in this folder

```
grubshelf-hyperframes/
│
├── DESIGN.md              ← GrubShelf brand guide (colors, fonts, spacing, motion)
├── frame.md               ← How tokens map to video scenes (read this if you're editing scenes)
│
├── design-system/         ← All the CSS that makes things look on-brand
│   ├── styles.css         ← Link this in any scene HTML file
│   ├── fonts/             ← Outfit, Inter, IBM Plex Mono (bundled)
│   └── tokens/            ← Individual token files (colors, spacing, type…)
│
├── scripts/
│   └── generate-scenes.js ← The main generator — run this to make scenes
│
└── scenes/
    └── example-expiry-spotlight/   ← Example output from the generator
        ├── scene-v1-hero-dark.html     (dark teal background, amber CTA)
        └── scene-v2-product-light.html (light app look, teal CTA)
```

---

## Setup — do this once

You need two things installed: **Bun** (a fast Node alternative) and **HyperFrames** (the video renderer).

**1. Install Bun** (if you don't have it)
Open Terminal and paste:
```
curl -fsSL https://bun.sh/install | bash
```

**2. Clone HyperFrames** (the video engine)
```
git clone https://github.com/heygen-com/hyperframes.git
cd hyperframes
bun install
```

**3. Install the HyperFrames skills** (adds the `hyperframes` command)
```
npx skills add heygen-com/hyperframes --all
```

That's it for setup. You only do this once.

---

## How to generate scenes

Open Terminal, go to this folder, then run:

```
node scripts/generate-scenes.js "your brief here"
```

**Examples:**
```
node scripts/generate-scenes.js "Feature spotlight: pantry expiry tracking"
node scripts/generate-scenes.js "Marketing hero: grubshelf reduces food waste"
node scripts/generate-scenes.js "Onboarding: first pantry scan"
```

The script reads your brief, picks 2–3 visual styles that fit, and saves HTML files to the `scenes/` folder. It also prints the exact commands to validate and render them.

---

## How to preview a scene

Open any `.html` file in `scenes/` directly in your browser — just double-click it. You'll see the scene at full size with animations playing.

> **Note:** The fonts load from the `design-system/fonts/` folder, so keep the file in its subfolder inside `scenes/`.

---

## How to turn a scene into a video (MP4)

First validate, then render:

```
npx hyperframes validate scenes/my-scene/scene-v1-hero-dark.html
npx hyperframes render   scenes/my-scene/scene-v1-hero-dark.html
```

`validate` checks for any errors. `render` opens a headless browser, records the animations, and outputs an MP4 file next to the HTML.

---

## How to tweak a scene

Open the HTML file in any text editor. The things you'll most likely want to change are near the top of the `<style>` block:

- **Headline text** — search for `class="headline"` and edit the text
- **Subhead** — search for `class="subhead"`
- **CTA button label** — search for `class="btn-primary"`
- **Eyebrow label** — search for `class="eyebrow"`

Colors and fonts are set via CSS variables (e.g. `var(--gs-brand-primary)`). See `DESIGN.md` for what each one means.

---

## The three visual styles (archetypes)

The generator picks from these three styles based on your brief:

| Style | When it's used | Looks like |
|-------|---------------|------------|
| **Marketing Hero** | "marketing", "hero", "launch" in your brief | Dark teal background, amber CTA button, light text |
| **Product / App** | "feature", "demo", "onboarding" | Warm white background, teal button, card-based layout |
| **Warm Cream** | "reduce", "save", "benefit", "why" | Amber-cream background, deep teal headline, amber accents |

---

## Brand quick-reference

| Thing | Value |
|-------|-------|
| Product action color | Deep teal `#085041` |
| Marketing CTA color | Amber `#E8A020` |
| App background | Warm off-white `#F7F5F0` |
| Headline font | Outfit (bold, tight tracking) |
| Body font | Inter |
| Labels & data | IBM Plex Mono (always UPPERCASE) |
| Grocery items | Patrick Hand (handwritten look) |
| All animations | `cubic-bezier(0.22, 1, 0.36, 1)` — soft start, decisive finish |

Full details in `DESIGN.md`.

---

## Pushing to GitHub

**Step 1** — Create a new empty repo at [github.com/new](https://github.com/new).
Name it `grubshelf-hyperframes`. Leave everything else as default. Click **Create repository**.

**Step 2** — In Terminal, inside this folder, run these three lines (replace `YOUR_USERNAME`):

```
git init
git add .
git commit -m "initial: grubshelf hyperframes setup"
git remote add origin https://github.com/YOUR_USERNAME/grubshelf-hyperframes.git
git push -u origin main
```

Done — your repo is live on GitHub.

---

## Questions?

- **Something looks wrong visually** → check `DESIGN.md` for the correct token
- **HyperFrames won't validate** → check that the `design-system/styles.css` path in the HTML is correct
- **Video won't render** → make sure you ran `npx skills add heygen-com/hyperframes --all` in the hyperframes folder
