---
name: editorial-art-direction
description: >-
  Senior Editorial Art Direction, Opening Title Sequence & Anti-AI Taste Gate sub-skill
  orchestrated by documentary-production. Enforce on EVERY opening title drop,
  chapter title, motion graphic, historical explainer, and narration-to-clip match
  so titles sit simply and boldly over real immersive filmed clips (zero fake
  boxed/background AI title sheets), animations look genuinely produced by a senior
  editorial art department (zero childish cartoon SVGs, zero generic system fonts, zero
  busy AI-generated clutter), and every narration line is given full visual justice
  by the clips underneath.
---

# Editorial Art Direction, Opening Titles & Anti-AI Taste Gate (`editorial-art-direction`)

Specialist **Taste, Editorial Simplicity, Opening Title & Anti-AI Quality Gate** sub-skill orchestrated by [`documentary-production`](../documentary-production/SKILL.md) and working hand-in-hand with [`layered-motion-engine`](../layered-motion-engine/SKILL.md).

**MANDATORY Pre-Design Reading & Frame-by-Frame Reference Study (BEFORE Animating Anything):**
1. Read **[references/explainer_graphics_reference.md](./references/explainer_graphics_reference.md)** — Empirical frame-by-frame breakdown of ALL 6 editorial reference documentaries in `reference_videos/editorial_explainers/` (exact Narration-to-Artwork matrix, measured After Effects kinetic physics, real broadcast editorial color grounds, and text-on-frame placement).
2. **Study the Matching Editorial Reference Frame-by-Frame (`reference_videos/editorial_explainers/`):** Before coding ANY animation for a film, extract/inspect a `3–4fps` contact strip of the closest matching sequence in `reference_videos/editorial_explainers/` (opening title, headline cut, map spotlight, border map, pie/bar chart, document highlight, or live-footage callout) and replicate **its exact manual layout restraint, negative space (`70%+`), typography scale, and kinetic physics** — NEVER improvise generic AI templates!
3. Read [references/design_restraint_guide.md](./references/design_restraint_guide.md) and verify local `@font-face` files in `assets/fonts/editorial/` (`Instrument Serif`, `Playfair Display`, `Libre Franklin`, `DM Sans`, `IBM Plex Mono`) + `assets/fonts/` (`Cormorant Garamond`, `Libre Baskerville`).

---

## 1. The Immersive Opening Title Sequence Law (Simple Bold Text Over Real Film)

Model opening titles strictly after **real broadcast editorial / cinema documentaries**:
1. **Immerse Inside the Real Scene First:** Open directly on your strongest, most atmospheric **real filmed clip** (crisp nat sound or swelling score, authentic motion and light) — NEVER cut to a fake synthetic background card!
2. **Simple, Confident Big Title Directly On Top of the Clip:**
   - Place **clean, large, editorial typography directly on top of the live filmed clip** (or cleanly masked *behind* a moving subject/landmark via `rembg`/RVM depth matte).
   - **STRICTLY BANNED ON OPENING TITLES:**
     - NO synthetic paper/card background covering the footage
     - NO boxed cards, decorative borders, fake corner brackets `[ ]`, fake dot grids, fake `"EPISODE 01"` / `"REC ●"` badges, or cluttered secondary overlays
     - NO childish bounce, spin, neon glow, or decorative heavy drop shadows (short contact shadows between real layers are right)
   - **Approved Craft:**
     - **Typography:** Large confident display serif (`InstrumentSerif-Regular.ttf` / `PlayfairDisplay-Bold.ttf` / `CormorantGaramond-SemiBold.ttf`) OR bold journalistic grotesque (`LibreFranklin-ExtraBold.ttf`), pure warm newsprint white (`#F6F4EF`), tight intentional tracking, `1–2` clean lines max.
     - **Entrance:** Clean clip-path mask wipe-up or restrained opacity/tracking settle (`380–550ms`, `easeOutExpo`), holding quietly over the moving scene before dissolving cleanly out.
     - **Readability Scrim (Only If Bright Sky Behind Text):** Whisper-soft wide gradient (`rgba(14,15,18,0.0)` → `rgba(14,15,18,0.28)`), completely invisible as a "box."

---

## 2. Narration-to-Clip Visual Justice (Every Line Earns Its Exact Shot)

Every spoken sentence in `narration_script.md` MUST be given full visual justice by the clip playing underneath:
- **Match Emotional Weight & Subtext:** Intimate confession → intimate human light/eyes/quiet space; scale/awe → wide architectural or horizon reveal; historical reveal → sharp historical visual or exact place landmark; humor/warmth → genuine candid human expression.
- **Kill Lazy Placeholder B-Roll:** Never drop random walking/ground/sky filler underneath an important narration beat just to fill time. If a clip doesn't elevate the spoken line, cut it and find a shot that genuinely does the words justice.

---

## 3. The Anti-AI / Anti-Childish Editorial Design Law (Simplicity = Professionalism)

Why do AI-generated animations look childish, generic, and amateur? Because AI over-decorates with fake cartoon SVGs, generic fonts, muddy rainbow colors, and cluttered boxes. **Broadcast editorial design is shockingly simple, typographically razor-sharp, and built on real photography/footage.**

### STRICTLY BANNED (Instant Reject — Redesign Immediately)
1. **Childish Hand-Coded SVG Cartoons / Clipart:** NEVER code crude SVG stick-figures, cartoon airplanes/trains/buildings/clouds/trees, goofy icons, or PowerPoint clipart. Use **real photography, real filmed clips, real Natural Earth vector coastlines (`assets/maps/`), real cropped documents, and clean geometric hairlines (`1px` rules, crisp typographic scales)**.
2. **Generic Fallback Fonts (`Arial`, `DejaVu Sans`, `Liberation Sans`, `Georgia`, `system-ui`):** Every HTML5/Canvas/SVG motion graphic MUST explicitly load verified `@font-face` `file://` fonts from `assets/fonts/editorial/` or `assets/fonts/`.
3. **Fake AI Template Clutter:** No repeating fake parchment borders, fake dot-matrices, fake corner ticks, fake sticky-note boxes, or 5 competing cards jammed onto one frame. Leave **`>= 40%` clean negative space**.
4. **Generic / Muddy Multi-Color Palettes:** Lock **ONE cohesive palette per film**:
   - **Grounds:** Pure editorial ink charcoal (`#121316`) OR crisp warm newsprint (`#F5F2EB`) — or **direct live filmed footage**.
   - **Text:** `#F6F4EF` (on dark/film) / `#141518` (on light).
   - **ONE Signature Editorial Accent Color Only** per film (e.g., Editorial Ochre `#E5B84B`, Editorial Vermilion `#C8432E`, or Cartographic Cobalt `#2A5C8A`) — NEVER clashing multi-color rainbows!

### Mandatory Blunt Art-Director Kill Switch (Before Shipping ANY Animation)
Inspect every rendered graphic's contact sheet & motion strip and answer honestly:
> **"Does this genuinely look like a senior editorial art director designed it — simple, bold, editorial, full of personality — OR does it look childish, generic, or AI-generated?"**

- If the honest answer is *"childish / generic / AI-looking"* → **DO NOT SHIP IT.** Either:
  1. **Strip away 60% of visual clutter** — keep 1 crisp idea, 1 real photo/map/clip, razor-sharp typography from `assets/fonts/editorial/`, bold scale contrast, and 1 disciplined accent color, OR
  2. **Replace the weak synthetic graphic with bold, minimal editorial typography directly over a stunning real filmed clip** (confident simplicity ALWAYS beats a forced AI graphic!).
