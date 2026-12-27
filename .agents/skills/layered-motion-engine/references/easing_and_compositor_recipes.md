# Easing Curves, 12 fps Poses & hand-made editorial Compositor Recipes

Concrete numeric parameters **calibrated strictly against frame-by-frame forensics of all 6 editorial reference films** in `reference_videos/editorial_explainers/` (see [`explainer_graphics_reference.md`](../../editorial-art-direction/references/explainer_graphics_reference.md)).

> **CRITICAL ANTI-AI RULE:** NEVER use the deprecated "fake tilted dark charcoal desk + dot-grid + corner brackets + stacked heavy-shadow cards" AI template! Use **crisp newsprint/light-slate/terracotta editorial canvases on living paper OR direct-on-live-footage / darkened-satellite imagery**, `70%+` negative space, razor-sharp `1px–2px` geometry, invisible baseline mask reveals (`280–380ms`), hard rhythmic evidence cuts, and verified `@font-face` fonts from `assets/fonts/editorial/`.

---

## 1. Approved hand-made editorial Cubic-Bezier & Kinetic Physics Palette

Never use `linear` for entrances, wipes, map draws, or sweeps. Match real After Effects manual curves:

| Curve Name | CSS `cubic-bezier(...)` | Exact Hand-Made editorial Use | Typical Duration |
| :--- | :--- | :--- | :---: |
| **`easeOutExpo`** | `cubic-bezier(0.16, 1, 0.3, 1)` | Invisible baseline mask text reveals (`translateY(100%->0%)`), `0.33s` map spotlight snap-magnify, title clip-path reveals | `280ms – 420ms` |
| **`easeOutQuint`** | `cubic-bezier(0.22, 1, 0.36, 1)` | Flat highlighter bar wipes, chart/bar mask reveals, `1.5px` vector connector draws | `320ms – 600ms` |
| **`easeInOutExpo`** | `cubic-bezier(0.87, 0, 0.13, 1)` | Dramatic radial pie-chart/data morph (`4% → 98%`), snappy camera whip-pan between map points | `500ms – 700ms` |
| **`easeInOutCubic`** | `cubic-bezier(0.65, 0, 0.35, 1)` | 3D satellite map pitch-up (`rotateX 55°→12°`), smooth border/route `stroke-dashoffset` draw, timeline camera scrub | `1000ms – 2800ms` |
| **`easeOutCubic`** | `cubic-bezier(0.33, 1, 0.68, 1)` | Subtle `fadeScale` (`0.97→1.0`) node settles & restrained archival dissolves | `300ms – 420ms` |
| **Micro-Creep (`linear`)** | `linear` *(ONLY for `1.00→1.02` hold drift)* | Whisper-subtle `1.5%–2%` life creep during crisp hard-cut headline/document holds | `1500ms – 2500ms` |

**Stagger Rule:** Stagger related chart bars, diagram nodes, or sequential words by `40–75ms` (`1–2` frames @ `24fps`).

---

## 2. Posing on Twos (replaces shutter blur)

Sample every curve above at 12 poses a second and hold each pose for two frames: `tp = floor(t * 12) / 12` (15 in a 30 fps film). No motion blur on graphics or text. The camera is sampled at the full frame rate. The one exception is a tracking transition, where a short blur peaks on the cut. The layered engine does all of this.

---

## 3. Authentic hand-made editorial Compositor Blueprints (Synced to `reference_videos/editorial_explainers/`)

**Mandatory Font Loading:** Every HTML5/Canvas/SVG compositor MUST embed verified local `@font-face` files from `assets/fonts/editorial/` (`InstrumentSerif-Regular/Italic`, `PlayfairDisplay-Bold`, `LibreFranklin-Medium/Bold/ExtraBold`, `DMSans-Medium/Bold`, `IBMPlexMono-Regular/Medium`) + `assets/fonts/` (`CormorantGaramond`). Keep bottom `10%` (`MarginV >= 96px` @ `1080p`) calm for locked subtitles.

### 1. `ImmersiveLiveTitle` — Simple Big Editorial Title Over Live Film (`01` `00:06`, `01:09`; `04` `01:03`)
- **Stage:** 100% live moving filmed clip (or aerial shot) — **ZERO synthetic background card, ZERO border, ZERO corner brackets, ZERO overlay badges!**
- **Type:** Huge pure warm newsprint white (`#F6F4EF`) `Instrument Serif` (or `Playfair Display` / wide-tracked `Libre Franklin ExtraBold`), `1–2` clean lines, whisper-subtle gradient scrim (`max 0.25` opacity) *only* if bright sky sits behind letters.
- **Physics:** Crisp upward baseline mask reveal (`overflow: hidden` `translateY(105% -> 0%)`, `380ms`, `easeOutExpo`), optional `rembg`/RVM foreground subject mask so letters sit cleanly *behind* moving architecture/people.

### 2. `HeadlineEvidenceCut` & `ArchivalDocumentReveal` (`02` `00:25–00:30`, `07:00`; `04` `08:15–08:35`; `05` `08:15`)
- **Stage:** **Flat crisp newsprint off-white (`#E6E6E2` or `#F8F7F3`) filling 100% of the frame** with **`70%` clean negative space** (or full-bleed real printed document/law/broadsheet page). ZERO tilted dark desk, ZERO fake drop shadows!
- **Highlight:** ONE razor-sharp flat highlighter strip (editorial yellow `#F2C94C`, coral-rose `#D86C88`, or vermilion `#D64531`) wiping cleanly left-to-right (`320ms`, `easeOutQuint`) across the exact spoken words.
- **Physics:** **HARD CUTS** between consecutive headlines (`1.5–1.8s` each) with subtle `1.00 → 1.02` micro-creep (zero bouncy fly-in cards!).
- **SFX (`±1 frame`):** Crisp dry paper tap / felt highlighter swipe (`-20 dB`).

### 3. `MapSpotlightZoom` — Satellite/Vector Spotlight & Measure Line (`03` `00:16–00:25`, `00:39`)
- **Stage:** High-contrast real satellite imagery or clean dark archival Natural Earth cartography (`assets/maps/`).
- **Physics (Exact 3-Beat Editorial Choreography):**
  1. Draw crisp `2px` white circular outline around target (`stroke-dashoffset`, `1.0s`, `easeInOutCubic`).
  2. Smoothly darken & desaturate everything *outside* the circle (`brightness 1.0 → 0.25`, `1.2s`), illuminating the target naturally.
  3. **`0.33s` SNAP-MAGNIFY (`easeOutExpo`, `1.0x → 2.4x` posed on twos, no blur)** → lock dead still while a `1.5px` dashed white measure line + crisp `IBM Plex Mono` distance (`13 KM`) reveals.
- **SFX (`±1 frame`):** Soft air draw on ring, tight subtle whoosh-thump on the `0.33s` snap zoom.

### 4. `HistoricalMapEvolution` — Borders, Empires & Urban Growth (`04` `00:47–00:52`; `05` `01:55–02:35`; `06` `03:15`, `06:15`)
- **Option A (Dark Satellite Borders):** Deep navy/charcoal satellite map pitching smoothly upright (`rotateX 55° → 12°`, `easeInOutCubic`) while a crisp `2px` white border draws (`stroke-dashoffset`, `1.5s`), followed by ONE warm burnt-orange/terracotta territory tint (`mix-blend-mode: color/multiply`) and wide-tracked uppercase `Libre Franklin` labels slicing up via `350ms` baseline masks.
- **Option B (Warm Topographic Empire/City Growth):** Warm beige land (`#E2DFD3`) + muted blue-grey water (`#C8D9DF`) + ONE bold terracotta wash (`#B6492D`) expanding across verified historical eras alongside a bold rolling odometer year (`Instrument Serif` / `Libre Franklin ExtraBold` masking vertically digit-by-digit).
- **SFX (`±1 frame`):** Subtle cartographic brush + crisp mechanical year click.

### 5. `EditorialDataChart` & `ScaleBracketComparison` (`02` `05:41–05:47`; `05` `06:35`; `01` `00:27`, `01:06`)
- **Stage:** **Flat pure off-white (`#F7F7F5`) OR muted editorial slate (`#555B60`)** — ZERO gradients, ZERO bevels, ZERO boxes. Cut paper shapes may cast one short contact shadow.
- **Layout:** Clean `Instrument Serif` / `Libre Franklin Bold` chart title + tiny uppercase `IBM Plex Mono` `SOURCE:` line at top; flat geometric bars or pie circle with `0.5px` horizontal rules and ONE single-color highlight annotation (`1ST NK NUKE TEST`) — OR clean `rembg` photographic scale cutouts paired with razor-thin `1px` architectural measurement brackets (`[`).
- **Physics:** Matte-mask reveal (`600ms`, `easeOutQuint`) + `330ms` baseline-mask number/label reveals + smooth `600ms` `easeInOutExpo` comparative sweep (`4% → 98%`).
- **SFX (`±1 frame`):** Crisp subtle woodblock/editorial tick.

### 6. `UrbanSystemExplainer` & `EditorialCutoutDiagram` (`05` `03:15`, `04:15–05:55`)
- **Stage:** `80%` clean negative space on flat terracotta (`#D46D4B`), pure off-white (`#F6F6F2`), or soft muted map ground.
- **Elements:** Real `rembg` photographic archival cutout or clean `2px` outlined focal circle connected via straight `1.5px` vector lines (`stroke-dashoffset`, `350ms`) to ultra-clean architectural line schematics — ZERO cartoonish filled SVGs!
- **SFX (`±1 frame`):** Soft ink/line stroke + subtle tap on node settle.

### 7. `HistoricalTimeline` & `PastVsPresentSplit` (`03` `00:48–01:00`; `04` `04:15`; `06` `06:35`)
- **Year-Scrub Over Real Imagery:** Real historical/modern photographs or maps cutting crisply beneath ONE centered `Instrument Serif` / `Libre Franklin` year (`2023` → `2019` → `2013` → `2005`) with zero busy timeline UI clutter.
- **Then-vs.-Now Split / Archival Blend:** Clean `1.5px` white hairline vertical split (`power3.inOut` wipe posed on twos, no blur) OR live camera footage softly double-exposing into real vintage maps/engravings (`mix-blend-mode: multiply`).

### 8. `LiveFootageCallout` & `MinimalLocationCue` (`02` `01:00`; `05` `00:48`, `03:55`; `06` `02:55`)
- **Minimal Location Marker:** Zero box — ONE micro geometric marker (`▼ City` or `X City, Country`) + crisp white `Instrument Serif` / `Libre Franklin` text floating directly over live footage (`280ms` baseline mask-in).
- **On-Footage Concept Arc:** Keep the live shot rolling and draw ONE thin `2px` white curved arc + 2 tiny hollow circle nodes (`O IDEA A`, `O IDEA B`) directly in the clean sky/negative space of the frame!
