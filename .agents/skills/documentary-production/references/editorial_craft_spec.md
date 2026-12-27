# Editorial Craft Specification — All-Out Editorial Documentary Motion Craft & Dynamic Pacing

This specification defines **Rule 4** and **Rule 7 pacing** in concrete visual, motion, and structural terms so every film is visually magnetic, packed with high-craft editorial motion graphics, deeply cinematic, and NEVER boring.

---

## 1. Strictly Banned Anti-Patterns (Automatic Build Rejection)

### A. Banned AI-Slop, TikTok Spillover & Crude Photo Motion
- Ugly static corner location/date stamp boxes (`location_stamp`).
- Generic floating callout boxes, pills, arrows, or neon template-app templates (`callout_text`).
- Cheap full-screen animated chapter title card templates (`chapter_card`).
- **TikTok/Reels word-by-word karaoke captions**, bold ALL-CAPS neon sans-serif popups, emoji spam, cartoon stickers, loud gaming-style graphics, comic thick borders.
- Robotic repetitive `1.07x` zoom spam (`slow_push_in`) or manic `1.15x–1.25x` talking-head punch-in zoom spam.
- **Crude FFmpeg `zoompan=`** or stiff linear PIL resize for photo/document sequences.
- Cheesy template-app transitions: whip-glitches, spin zooms, RGB chromatic flashes, light-leak spam.

### B. Banned Lazy / Timid / Boring Editing
- Holding back to just 1–2 token motion graphics across an entire documentary.
- Gluing raw clips end-to-end with flat uniform shot lengths (e.g., every shot ~4.0s).
- Dropping static freeze-frame photos/screenshots raw onto black.
- Muting raw clip audio globally or slapping flat looped elevator music underneath dead silent picture.

---

## 2. The All-Out Editorial Documentary Creative Arsenal (Layered Engine, Stack)

Route **ALL** motion sequences through `.agents/skills/layered-motion-engine/SKILL.md` (`1080p/24fps` deterministic HTML5/CSS/SVG/Canvas/WebGL via headless Chrome/Playwright or Remotion — NEVER linear easing, ALWAYS 12 fps poses with no blur on graphics, ALWAYS synced micro-SFX `±1 frame`, ALWAYS `≥ 8/10` on our 10-Dimension Art-Director Rubric):

1. **Tactile Archival Materiality:** Warm matte paper (`#ECE4D5`/`#D9CFBB`) or dark slate editorial desk (`#1A1714`) with `12fps` posterized paper/halftone grain (`≤ 0.04` amplitude), realistic multi-pass soft shadows, and soft vignette harmonized with `assets/color/film_print_grade.py`.
2. **Layered 2.5D Multi-Photo Collages, Gliding Photo Walls & Film-Strip Montages:** Staggered archival print boards (`40–85ms` staggers), contact film strips, smooth `easeOutExpo`/`easeOutQuint` arrivals, organic tilts, gentle 2.5D camera glides, and synced shutter/paper micro-SFX.
3. **Subject Cutouts & Text-Behind-Subject Depth Reveals:** Foreground subject extracted via `rembg` (photos) or RVM/SAM2 (video) with `1–2px` feather + anti-halo erosion, floating in Z-depth parallax with soft shadow and understated editorial serif typography or archival grids gliding cleanly *behind* the subject.
4. **Animated Documents, Emails, Boarding Passes, Receipts, Messages, Articles & UI Breakdowns:** 2.5D perspective drift, `mix-blend-mode: multiply` warm amber highlighter sweeps, terracotta hand-drawn underlines, editorial `ZoomLens` detail loupes, and synced paper/felt-marker/click micro-SFX.
5. **Global Natural Earth Maps, Animated Travel Routes & Zoom-Ins:** Real vector coastlines from `assets/maps/` (`ne_110m_countries.geojson` / `world_countries_110m.topojson`), dark archival slate or warm atlas paper cartography, cubic-bezier quadratic flight/transit arcs, zoom-ins, arrival pulse rings, and restrained tracked labels.
6. **Dedicated Historical Explainer Animations (Mandatory on Every History Beat — Zero Wallpaper B-Roll):** Whenever narration enters Rule 2 Layer 1 (*Verified Place History & Context*), build bespoke fact-locked editorial documentary animations explaining the history clearly — **`HistoricalTimeline`** era scrubs, **`HistoricalMapEvolution`** (shifting borders, trade routes, land reclamation, transit/urban expansion on `assets/maps/`), **`ArchivalDocumentReveal`** (broadsheets, treaties, urban blueprints with multiply highlighter sweeps), **`PastVsPresentSplit`** (then-vs.-now visual contrast against modern footage), **`UrbanSystemExplainer`** (animated architectural/policy/economic schematics & proportional charts), and **`CutoutHistoricalStaging`** (2.5D archival parallax). Every date, figure, quote, and map boundary MUST match the verified Research Dossier in `production_blueprint.md`.
7. **Bespoke Editorial Chapter Openers & Tactile Match-Cut Graphic Bridges:** Purpose-built archival typography/collage openers and physical match-cut graphic transitions connecting scenes cleanly.

**Pattern Budget Law:** Never repeat the exact same motion graphic layout twice in a row. Vary archetypes across the film (`FlightMap` → `HistoricalMapEvolution` → `ArchivalDocumentReveal` → `PastVsPresentSplit` → `PhotoBoard` → `CutoutTextBehind` → `HistoricalTimeline` → `UrbanSystemExplainer`).

---

## 3. Anti-Boring 3-Mode Documentary Architecture & Dynamic Pacing Contrast

Alternate intentionally across **3 Documentary Modes** targeting **`~35%–48%`** living/breathing non-VO space:
- **`mode_a_verite` (Verité Living Place):** Zero VO, music stripped to silence/bare air, real cleaned nat sound brought forward over a seamless continuous scene ambience bed.
- **`mode_b_musical` (Cinematic Musical Sequence):** Zero VO, emotionally dynamic multi-movement indie-documentary score (building, dropping to silence before key lines, swelling on payoff) + crisp layered ambient texture.
- **`mode_c_vo` (Intimate Reflective VO + All-Out Editorial Motion Graphics):** Personal late-night narration paired with bespoke editorial motion sequences, visual-verbal lock, and earned post-line breathing space.

### Mandatory Dynamic ASL Contrast (Reject Flat Monotonous Pacing)

| Sequence Energy | Target Shot Length | Motivation & Rhythm |
| :--- | :---: | :--- |
| **Kinetic Hooks, Hustle, Transit & Motion Explainers** | **`0.8s – 2.2s`** | Cut on physical motion vectors, footsteps, door slides, match-cuts, visual reveals, and musical beats. |
| **Observational Story Beats** | **`2.6s – 4.4s`** | Cut on spoken clause pivots, gaze shifts, or visual-verbal turns — zero arbitrary uniform grids. |
| **Deep Realizations, Atmosphere & Emotional Holds** | **`4.5s – 7.5s`** | Earned unhurried holds where ambient soundscapes and music swells carry emotional weight. |
| **Act Breath Transitions** | **`1.0s – 1.8s`** | Clean black breath with trailing L-cut tail and pre-lapped J-cut incoming ambience. |

Every timeline is programmatically checked by `tools/validate_film_build.py` to verify BOTH kinetic cuts (`<= 2.4s`) AND earned holds (`>= 4.2s`) with real duration variance (standard deviation `>= 0.9s`).
