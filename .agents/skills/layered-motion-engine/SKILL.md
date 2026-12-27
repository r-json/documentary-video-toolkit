---
name: layered-motion-engine
description: >-
  Specialist layered 3D / 12 fps editorial documentary motion graphics
  sub-skill orchestrated by documentary-production. Use whenever designing, building,
  or QA-gating code-rendered 1080p/24fps motion graphics: archival paper/desk boards
  with 12fps organic grain, 2.5D multi-photo collages/photo walls/film strips,
  rembg/SAM2/RVM subject cutouts & text-behind-subject reveals, animated documents/
  emails/receipts/messages/UI with multiply highlighter sweeps, offline Natural Earth
  maps & travel routes (assets/maps/), timelines, comparison split-screens, data/system
  diagrams, visual metaphors, bespoke editorial chapter openers, tactile match-cut
  bridges, five look presets, tracking transitions, and 10-dimension Art-Director QA —
  strictly filtered to block TikTok/Reels slop and crude FFmpeg zoompan.
---

# Editorial Motion Stack (`layered-motion-engine`)

Specialist **Rule 4** motion-graphics sub-skill orchestrated by [`documentary-production`](../documentary-production/SKILL.md). Integrates the audited engines, animation physics, editorial component blueprints, video-forensics tools, and Art-Director QA rubrics from several open motion-design projects, credited in [`docs/ATTRIBUTION.md`](../../../docs/ATTRIBUTION.md).

## 0. The layered engine (start here)

[`engine/`](./engine/) is the default renderer for every graphic. Law and reasons: [`layered_motion_guide.md`](../documentary-production/references/layered_motion_guide.md).

```bash
.venv/bin/python .agents/skills/layered-motion-engine/engine/render_layered.py scene.js --out M1.mp4 --look 4 --cues cues.json --sheet   # then --draft, then neither
```

A scene is one function. Copy [`examples/layered_scene.js`](./engine/examples/layered_scene.js):

```js
window.SCENE = (S, { add, camera, track, at }) => {
  S.dur = 6; const L = S.look;
  add({ id: 'wall',  layer: 1, z: -900, w: 4000, h: 2200, fill: L.tones[3] });
  add({ id: 'photo', layer: 2, x: -300, z: -300, w: 700, h: 500, torn: 12, img: 'shophouse', enter: { at: at('house'), how: 'drop' } });
  add({ id: 'word',  layer: 3, x: 350, z: -280, w: 700, h: 200, text: 'sold twice', size: 150, wordsAt: [at('sold'), at('twice')] });
  add({ id: 'edge',  layer: 4, x: -900, y: 420, z: 550, w: 600, h: 500, torn: 28, fill: L.deep });
  camera([0, { z: 1800, ry: -3 }], [6, { z: 1450, ry: 2, x: 60 }]);
};
```

- `add`: `x y z rx ry rz w h`, one of `text | img | html | svg`, `torn`, `sides`, `shadow`, `enter {at, how: drop|slide|unfold|peel|rip|pop|set}`, `exit`, `marks [circle|underline|highlight|arrow|note]`.
- `at('word', n)` is the time the n-th spoken word starts, from `--cues`. A missing word stops the build.
- `--images dir` loads photos by file name; `--alpha` renders a transparent `.mov` for live film; `--accent` sets the one accent.
- Master renders write `M1.motion.json` beside the video. Do not edit it by hand: it is the evidence for validator check 13.
- Text on a tilted surface needs that surface's rotation **and** a position on its plane, or it sinks in.

Read these companion specifications **AND study `reference_videos/editorial_explainers/` frame-by-frame** before authoring any motion graphic:
- **[`editorial-art-direction/SKILL.md`](../editorial-art-direction/SKILL.md)**, **[`explainer_graphics_reference.md`](../editorial-art-direction/references/explainer_graphics_reference.md)** & **[`design_restraint_guide.md`](../editorial-art-direction/references/design_restraint_guide.md)** — **MANDATORY MANUAL-EDITORIAL TASTE GATE:** Exact frame-by-frame Narration-to-Artwork matrix & After Effects kinetic physics distilled from all 6 editorial reference films (`reference_videos/editorial_explainers/`), simple bold editorial titles directly over real live filmed clips, crisp newsprint/slate/satellite grounds (`70%+` negative space, zero fake tilted dark AI desks or dot-grids), verified editorial typography (`assets/fonts/editorial/`), and the blunt "Would This Air on Broadcast?" Kill Switch.
- [`docs/motion_capability_matrix.md`](../../../docs/motion_capability_matrix.md) — Complete capability matrix & Conflict Filter hierarchy.
- [references/easing_and_compositor_recipes.md](./references/easing_and_compositor_recipes.md) — Exact Hand-Made editorial cubic-bezier curves, 12 fps pose rules, and empirical editorial compositor blueprints.
- [references/art_director_rubric.md](./references/art_director_rubric.md) — 10-Dimension Art-Director Review Rubric (`≥ 8/10` Ship Gate) + 5/10 anti-patterns checklist.

---

## 1. All-Out Creative Mandate & Strict Conflict Filter

### GO ALL-OUT (Stop Holding Back)
- **NEVER** limit motion graphics to 1–2 token shots. Actively deploy bespoke, code-rendered editorial documentary motion graphics across **EVERY ACT** whenever they heighten curiosity, visualize emotion/scale/time/systems, reveal geography, show real evidence, or keep visual momentum electric.
- **Pattern Budget:** Never repeat the exact same graphic template back-to-back — vary layouts intentionally across the film.

### ALWAYS Preserved (Conflict Filter — Never Override)
- **Canonical Color Grade:** `assets/color/film_print_grade.py` (`build_film_print_grade`) + `assets/color/warm_negative_film.cube` on all filmed clips. Harmonize synthetic graphics to the same warm matte film palette without overriding filmed footage color.
- **Cinema Serif Subtitles:** Verified static `Cormorant Garamond Medium`, `#F3EFE6`, sentence case, bottom safe zone `8%–10%` (`MarginV >= 96px` @ `1080p` kept visually calm in every graphic!), soft drop shadow ONLY.
- **Documentary Architecture & Sound:** 3-Mode breathing, dynamic ASL contrast, `300ms–750ms` constant-power crossfades + continuous scene ambience beds, `0`-retake `vo_master.wav`, zero clip recycling, 100% Rule 10 location alignment.

### STRICTLY BLOCKED (Instant Build Failure)
- **ZERO Childish, Generic, or AI-Generated-Looking Graphics:** NO crude hand-coded SVG cartoons/clipart, NO browser/system fallback fonts (`Arial`, `DejaVu Sans`, `Liberation Sans`, `Georgia` — ALWAYS embed `@font-face` from `assets/fonts/editorial/` or `assets/fonts/`), NO fake boxed/background opening title cards replacing live film, NO repetitive fake dot-grids/corner-brackets/cluttered overlays, NO muddy rainbow multi-color palettes.
- ZERO TikTok/Reels word-by-word karaoke captions, ALL-CAPS bold neon sans-serif popups, emoji spam, cartoon stickers, loud gaming-style graphics, comic thick borders.
- ZERO ugly static corner location stamps (`location_stamp`), boxy callout pills (`callout_text`), or generic template `chapter_card`.
- ZERO crude FFmpeg `zoompan=`, stiff linear PIL resizes, robotic `1.07x` `slow_push_in`, or manic `1.2x` talking-head punch-in zoom spam.

---

## 2. Deterministic Rendering Engine & Full Creative Arsenal

Render EVERY motion graphic deterministically (`drawFrame(t)` / `window.setProgress(p, frameIdx)`) at `1080p/24fps` via headless Chromium/Playwright (`.venv/bin/python` + Playwright Chromium verified) or Remotion/WebGL/Three.js, saving into `film_XX/project/motion/`:

1. **Tactile Materiality:**
   - Archival warm matte paper (`#ECE4D5` / `#D9CFBB`) or dark slate editorial desk (`#1A1714` radial pool) — NEVER flat `#000000` or blinding `#FFFFFF`.
   - Organic `12fps` posterized SVG `feTurbulence` grain (`≤ 0.04` luminance amplitude) + subtle halftone/paper fiber accents + multi-pass realistic drop shadows.
2. **Real Motion Physics:**
   - Zero linear easing on entrances, pans, highlights, or arcs. Use `easeOutExpo (0.16,1,0.3,1)`, `easeOutQuint (0.22,1,0.36,1)`, `easeOutCubic (0.33,1,0.68,1)`, `easeInOutCubic (0.65,0,0.35,1)`, `materialEmphasized (0.2,0,0,1)`, `fadeScale` (`380ms`, `0.97→1.0`), `slideUp` (`340ms`, `6%` glide), and `40–85ms` layer staggers.
3. **12 fps Poses, No Blur:**
   - Graphics and text hold each pose for two frames (15 fps poses in a 30 fps film) and stay razor sharp. The camera runs at full rate. Blur appears only inside a tracking transition.
4. **Full Editorial Creative & Historical-Explainer Arsenal (Fact-Locked to `production_blueprint.md`):**
   - **MANDATORY HISTORY-TO-VISUAL RULE:** Whenever narration enters Layer 1 (*Verified Place History & Context* — explaining origins, urban evolution, policy, architecture, trade, or cultural history), **NEVER** leave generic B-roll wallpaper on screen. Build purpose-designed **editorial documentary Historical Explainer Animations** with every year, number, label, quote, and map boundary verified against the Research Dossier in `film_XX/scripts/production_blueprint.md`:
     - **`HistoricalTimeline`:** Multi-decade/century era-scrubbed timeline axis with cubic-bezier camera travel, dated milestones, archival pins, and crisp index/watch micro-SFX.
     - **`HistoricalMapEvolution` (`assets/maps/`):** Evolving Natural Earth vector cartography animating shifting borders, colonial/trade routes, land reclamation, migration flows, or rail/urban grid expansion with zoom-ins into exact districts.
     - **`ArchivalDocumentReveal` / `DocumentHighlight`:** Aged archival broadsheets, treaties, urban blueprints, historical quotes, emails, boarding passes, receipts, messages, and UI breakdowns with 2.5D camera drift, `mix-blend-mode: multiply` warm amber highlighter sweeps, terracotta red-pen underlines/circles, and `ZoomLens` detail loupes.
     - **`PastVsPresentSplit` / `SplitComparison`:** Animated then-vs.-now vertical/diagonal split-screens and side-by-side contrasts pairing historical/archival visuals against live modern footage (showing what survived, vanished, or transformed).
     - **`UrbanSystemExplainer` / `DataDiagram`:** Clean editorial animated schematics explaining *how a place works* (housing/policy flows, architectural cross-sections, trade/economic mechanics, density/cost/population charts, visual metaphors).
     - **`CutoutHistoricalStaging` / `CutoutTextBehind` (`rembg` / SAM2 / RVM):** Foreground subject or archival cutout (`rembg` installed in `.venv`, `1–2px` feather + anti-halo erosion) staged in 2.5D/3D Z-depth parallax with tracked serif dates/titles or archival grids gliding cleanly *behind* the subject.
   - **Core Editorial & Rhythmic Motion Suite:**
     - **`PhotoBoard` / Gliding Photo Wall / 35mm Film Strip:** Staggered 2.5D multi-photo collages, photo walls, and contact film strips with organic tilts, realistic shadows, and shutter/paper micro-SFX.
     - **`FlightMap` (`assets/maps/`):** Global Natural Earth vector travel maps with eased quadratic route arcs, concentric arrival pulses, and tracked editorial labels.
     - **`BespokeChapterOpener` & `MatchCutBridge`:** Custom archival typography/collage chapter openers (never generic `chapter_card` templates) and tactile match-cut graphic bridges connecting scenes on physical motion vectors.
5. **Reference Motion Extraction:**
   - When an inspiration video is supplied, extract `15fps` `6x3` motion burst sheets + CV trajectory/easing fits (`re_edit.py track-video` + `easing.ts`) into a reusable numeric Editorial `style.md` card & `film_XX/scripts/cinema_grammar_blueprint.md`.

---

## 3. Mandatory Art-Director QA Ship Gate

Before ANY rendered motion asset enters `final_edit_plan.json`:
1. Run `.agents/skills/layered-motion-engine/scripts/motion_qa_sheet.py` to generate BOTH an **`8fps` tiled contact sheet** AND a **`10fps` motion strip** into `film_XX/project/qc/`.
2. **Visually inspect every sheet (`read_file`)** checking framing, bottom `10%` subtitle safe zone, reading time (`≥ 0.3s/word + 0.5s` settled hold), and middle-frame easing smoothness.
3. Score all **10 dimensions** of [references/art_director_rubric.md](./references/art_director_rubric.md). **Every score MUST be `≥ 8/10`** — reject any 5/10 generic graphic and iterate structurally until broadcast-documentary grade.
4. Lock tactile micro-SFX (`paper_rip`, `paper_slide`, `marker_sweep`, `shutter`, `air_whoosh`; full list in `tools/build_score.py`) within **`±1 frame` (`±42ms`)** of every visual transient peak.
