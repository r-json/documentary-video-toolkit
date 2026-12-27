# Art-Director Review Rubric & 5/10 Anti-Patterns Checklist

Ten dimensions, scored honestly on every sequence. Sources: [`docs/ATTRIBUTION.md`](../../../../docs/ATTRIBUTION.md).

---

## 1. Evidence Required Before Scoring Any Editorial Motion Sequence

Never approve a motion graphic from a single hero still. Inspect ALL THREE:
1. **Tiled Contact Sheet (`motion_qa_sheet.py --mode sheet`)**: 12–18 frames evenly spaced across the sequence with timestamps burned into the margin.
2. **Motion Strip (`motion_qa_sheet.py --mode strip --fps 10`)**: `10fps` strip across the fastest entrance, highlight sweep, or map arc to verify easing curves live in the *middle frames* (zero linear drift, zero pops, zero clipped cards).
3. **Edge Frames Check**: Frame 2 (after cut-in) and Frame `N-2` (before cut-out) to verify zero empty frames, zero half-built artifacts, and clean bottom safe zone (`MarginV >= 96px` @ `1080p`) for `Cormorant Garamond` subtitles.

---

## 2. The 10-Dimension Art-Director Ship Gate (Every Score MUST Be ≥ 8/10)

Score each dimension `1–10` honestly (`5` = competent but forgettable; `8` = broadcast documentary reel-worthy):

| # | Dimension | Documentary Cinema Evaluation Criteria |
| :-: | :--- | :--- |
| **1** | **Concept & Historical Clarity** | Does the graphic actively *explain* the spoken historical/documentary idea (timeline, map evolution, system, contrast) so viewers learn effortlessly rather than decorating empty time? |
| **2** | **Visual Hook / Money Shot** | Is there at least one frame worth screenshotting — tactile, authentic, specific to *this* place and history? |
| **3** | **Composition & Safe Zones** | Whole frame designed edge-to-edge; focal subject brightest; bottom `10%` calm for `Cormorant Garamond` serif subtitles. |
| **4** | **Motion & Camera Physics** | True 2.5D/3D depth & parallax, cubic-bezier snap-and-settle (`easeOutExpo`/`easeOutCubic`), 12 fps poses with no blur on graphics, a camera that never stops — ZERO linear `zoompan` drift. |
| **5** | **Variety & Pattern Budget** | Consecutive editorial beats use distinct layouts (e.g., `HistoricalMapEvolution` → `ArchivalDocumentReveal` → `PastVsPresentSplit` → `PhotoBoard`), never the same card twice in a row. |
| **6** | **Look & Materiality** | Tactile archival paper, matte desk, subtle 12fps grain (`≤ 0.04` amplitude), realistic soft multi-pass shadows harmonized with `assets/color/film_print_grade.py`. |
| **7** | **Craft, Accuracy & Legibility** | Crisp real document/photo/vector resolution, 100% fact-locked dates/numbers/labels verified against `production_blueprint.md`, readable at phone size, `≥ 0.3s/word + 0.5s` settled reading hold. |
| **8** | **Documentary Fit (Conflict Filter)** | ZERO TikTok karaoke captions, ZERO emoji/stickers, ZERO neon loud gaming-style boxes, ZERO override of `film_print_grade.py` on filmed footage. |
| **9** | **Sound Sync** | Paper rustle, felt highlighter swipe, camera shutter, or soft air whoosh transients lock within `±1 frame` (`±42ms` @ 24fps) of visual peaks, riding cleanly over continuous scene ambience. The music turns with the story and drops out before the line that matters. |
| **10** | **First-Watch Comprehension** | A first-time viewer at `1x` speed immediately grasps the email/map/photo evidence without pausing or replaying. |

**Ship Gate:** Every dimension `≥ 8/10`. If any dimension scores `< 8`, identify the **single weakest root cause** (e.g., flat background lighting, stiff linear motion, cramped safe zone, late highlight sweep), fix structurally, and re-inspect the contact sheet before proceeding (max 5 rounds).

---

## 3. Instant-Reject 5/10, Childish & AI-Slop Anti-Patterns

- **Fake AI Title Card Replacing Live Film:** Cutting to a synthetic paper/dark card with fake borders, corner brackets, dot grids, or badges for the opening title instead of dropping **simple, bold editorial text directly on top of an immersive real filmed clip**.
- **Childish Hand-Coded SVG Cartoons / Clipart:** Crude drawn SVG airplanes, buildings, stick-figures, clouds, or PowerPoint icons instead of real photography, real Natural Earth maps, real filmed footage, and razor-sharp typography.
- **Generic System / Fallback Fonts & Muddy Palettes:** Failing to embed real `@font-face` typefaces from `assets/fonts/editorial/` (falling back to `DejaVu Sans`/`Liberation Sans`/`Arial`) or using clashing multi-color rainbow schemes instead of ONE restrained editorial palette + ONE signature accent color.
- **Over-Decorated AI Clutter:** Jamming multiple boxes, fake registration crosshairs, badges, and busy grids onto one screen (`< 40%` negative space) instead of confident editorial simplicity (1 bold idea per screen).
- **Locked-off flat text slide:** Headline + subtext on a flat solid color with no depth, materiality, or camera movement.
- **Crude FFmpeg `zoompan` / linear resize:** Robotic constant-velocity scale with zero perspective, shadow, or easing curve.
- **Busy background fighting focal text:** High-contrast background clutter behind highlighted document lines or subtitles.
- **Orphaned / unreadable micro-text:** Tiny uncropped screenshots where the viewer cannot read the actual key line on mobile.
- **TikTok/Reels spillover:** Bouncing karaoke words, ALL-CAPS bold sans-serif popups, neon glow borders, or emoji stamps.
- **Dead silent graphic:** Tactile paper/highlight/photo animation playing with zero micro-SFX or with an abrupt 0ms audio cut.
