# Motion Capability Matrix

What the motion stack can do and which tool does it. Built by `.agents/skills/layered-motion-engine/`, orchestrated by `.agents/skills/documentary-production/SKILL.md`, enforced by `AGENTS.md` and `tools/validate_film_build.py`. Sources are credited in [ATTRIBUTION.md](./ATTRIBUTION.md).

> **Core Creative Mandate (Rule 4 — All-Out High-Craft Motion Graphics):** Stop holding back! Do NOT restrict motion graphics to 1–2 token moments. Deploy bespoke, code-rendered **editorial documentary motion graphics** liberally across the ENTIRE film wherever they heighten curiosity, visualize emotion/scale/systems/time, reveal geography, or keep visual momentum electric — while strictly blocking all TikTok/Reels/template-app slop via our Conflict Filter.

---

## 1. Capabilities

| Capability | What it gives you | Where |
| :--- | :--- | :--- |
| Layered 3D scenes | Six layer jobs, real camera, contact shadows, words fixed to surfaces | `engine/engine.js` |
| Stepped cadence | Graphics at 12 fps over 24 fps film, no blur, small overshoot | `engine/engine.js` |
| Five looks | Archival, collage, print, paper-cut, full 3D | `--look 1-5` |
| Render pipeline | Storyboard, 360p draft, 1080p master, transparent overlay | `engine/render_layered.py` |
| Easing curves | Measured cubic-bezier library | `references/easing_and_compositor_recipes.md` |
| Cutouts | `rembg`, SAM2 or RVM; text behind a subject | `rembg` in the environment |
| Maps | Natural Earth vector coastlines and routes | `assets/maps/` |
| Living score | Moods, written bridges, drops, 12 tactile effects | `tools/build_score.py` |
| Score measurement | Movements, drops, level range | `tools/music_analysis.py` |
| Quality gate | Contact sheet, motion strip, ten-dimension rubric | `scripts/motion_qa_sheet.py`, `references/art_director_rubric.md` |

---

## 2. All-Out Editorial Job Routing Table  

Every film SHOULD weave a rich variety of these motion archetypes across all acts (never repeating the same layout back-to-back):

| # | Editorial Archetype | Primary Engine & Technique | Output & QA Gate |
| :-: | :--- | :--- | :--- |
| **1** | **Documents, Emails, Boarding Passes, Receipts, Articles & UI Breakdowns** | Layered `1080p/24fps` HTML5/CSS/SVG in headless Chrome/Playwright or Remotion on archival matte desk, `12fps` grain, cubic-bezier 2.5D perspective drift, multi-pass soft shadows, `mix-blend-mode: multiply` warm amber highlighter sweeps + terracotta underline, 12 fps poses with no blur, synced paper/marker micro-SFX (`±1 frame`) | `8fps` sheet + `10fps` strip + Rubric `≥ 8/10` |
| **2** | **2.5D Multi-Photo Collages, Gliding Photo Walls & Film-Strip Montages** | Staggered archival print boards (`PhotoStack` / `Lineup` / horizontal 35mm contact film strip) with `40–85ms` staggers, `easeOutExpo`/`easeOutQuint` arrivals, realistic shadows, smooth 2.5D camera glides, 12 fps poses with no blur, synced shutter/paper micro-SFX | Sheet + strip + Rubric `≥ 8/10`; **ZERO FFmpeg `zoompan`** |
| **3** | **Subject Cutouts & Text-Behind-Subject Depth Reveals** | `rembg` (still photos) or RVM/SAM2 (video clips) extracting foreground subject (`1–2px` feather + anti-halo erosion), mounted at `translateZ(+28px)` with soft directional shadow and restrained editorial serif typography or archival grid passing cleanly *behind* the subject | Sheet + strip + Rubric `≥ 8/10` |
| **4** | **Minimalist Natural Earth Maps, Travel Routes & Geographic Zoom-Ins** | Offline global vector cartography in **`assets/maps/ne_110m_countries.geojson`** & **`assets/maps/world_countries_110m.topojson`** (`d3-geo` / HTML5 SVG / Three.js), dark archival slate or warm atlas paper harmonized with `assets/color/film_print_grade.py`, eased quadratic route arcs, zoom-ins, concentric arrival pulses, tracked editorial labels | Sheet + strip + Rubric `≥ 8/10` |
| **5** | **Historical Explainers: `HistoricalTimeline`, `HistoricalMapEvolution` & `ArchivalDocumentReveal`** | Dedicated broadcast-documentary historical animations whenever narration teaches place history: era-scrubbed multi-decade/century timelines with archival pins; evolving Natural Earth maps (`assets/maps/`) animating borders, trade routes, land reclamation, or transit growth; aged broadsheet/blueprint/treaty reveals with multiply highlighter sweeps & terracotta ink circles — 100% fact-locked to `production_blueprint.md` | Sheet + strip + Rubric `≥ 8/10`; Fact-checked vs Research Dossier |
| **6** | **`PastVsPresentSplit`, `UrbanSystemExplainer` & `CutoutHistoricalStaging`** | Animated then-vs.-now split-screen wipes comparing archival/historical context against live modern footage; clean animated architectural/policy/trade/economic system schematics & proportional data charts; 2.5D/3D parallax `rembg` archival cutouts with tracked serif dates behind subjects | Sheet + strip + Rubric `≥ 8/10` |
| **7** | **Bespoke Editorial Chapter Openers & Tactile Match-Cut Graphic Bridges** | Purpose-built kinetic archival typography/collage chapter openers (NEVER generic `chapter_card` templates!) and tactile match-cut graphic bridges (paper wipe, shutter blink, map-to-window scale match) connecting acts seamlessly with micro-SFX | Sheet + strip + Rubric `≥ 8/10` |
| **8** | **Reference Video Style & Motion Extraction (Phase 0)** | `15fps` `6x3` burst extraction (`style_ref.py`) + CV motion trajectory tracking (`re_edit.py track-video`) + 22-curve `easing.ts` fit → `cinema_grammar_blueprint.md` & reusable Editorial `style.md` card | Saved in `film_XX/scripts/cinema_grammar_blueprint.md` |
| **9** | **Mandatory Art-Director QA Gate (Kill 5/10 Graphics)** | `.agents/skills/layered-motion-engine/scripts/motion_qa_sheet.py` renders `8fps` tiled contact sheet + `10fps` motion strip → score all **10 dimensions** (`≥ 8/10` required on every dimension) | Stored in `film_XX/project/qc/` before timeline merge |

---

## 3. Non-Negotiable Conflict Filter Hierarchy

Whenever any external preset or pattern from the 10 repos conflicts with our documentary cinema identity, **this hierarchy ALWAYS wins**:

1. **HIGHEST PRIORITY — Canonical Documentary Standards (NEVER Overridden):**
   - **Color Grading:** Direct execution of **`assets/color/film_print_grade.py`** (`build_film_print_grade`) + **`assets/color/warm_negative_film.cube`** (reference node tree: `assets/color/warm_film_node_tree.md`). Zero generated LUTs, zero reference color matching, zero competing creative filters stacked on real footage.
   - **Subtitles:** Verified static cinema serif (**`Cormorant Garamond Medium`**, `#F3EFE6`, sentence case, bottom safe zone `8%–10%`, soft diffused drop shadow ONLY, zero boxes/strokes, 100% word-for-word locked to `narration_script.md`, absent during Mode A/B/silent holds).
   - **Documentary Architecture & Sound:** 3-Mode alternating structure (`mode_a_verite`, `mode_b_musical`, `mode_c_vo`), dynamic ASL pacing contrast (`0.8s–2.2s` kinetic cuts vs `4.5s–7.5s` earned holds), silky `300ms–750ms` constant-power audio crossfades + continuous scene ambience beds + `0.5s–1.8s` J/L-cuts, verified `0`-retake `vo_master.wav`, zero clip recycling with ruthless curation (`duplicate_count == 0`), and 100% Rule 10 location accuracy.
2. **STRICTLY BLOCKED (Programmatically Banned From All Films):**
   - TikTok/Reels word-by-word karaoke captions or ALL-CAPS bold sans-serif popups
   - Emoji pops, cartoon stickers, neon gaming/loud gaming-style graphics, comic thick borders
   - Ugly static corner location stamps (`location_stamp`), boxy callouts (`callout_text`), cheap template `chapter_card`
   - Manic `1.15x–1.25x` talking-head punch-in zoom spam or robotic `1.07x` `slow_push_in`
   - Crude FFmpeg `zoompan=` photo slideshows or static linear PIL resizes
3. **APPROVED ALL-OUT ROLE OF THE 10-REPO MOTION STACK:**
   - **Liberally & creatively deployed across every act** for **editorial documentary visual storytelling**: tactile archival paper/desk boards, 2.5D multi-photo collages & film strips, `rembg` subject cutouts & text-behind-subject reveals, animated documents/emails/receipts/messages/UI, Natural Earth maps & routes, timelines, split-screens, editorial data/system diagrams, visual metaphors, bespoke chapter openers, and tactile match-cut bridges — every single one passing the `≥ 8/10` Art-Director Ship Gate.
