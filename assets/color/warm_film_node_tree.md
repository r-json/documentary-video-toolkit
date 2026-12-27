# Senior DaVinci Resolve Studio Colorist Guide
## Warm Negative Film Print Look

- **Primary Source Camera:** `iPhone 13 Pro Max` (`Rec.709-A` / `Apple HLG Dolby Vision` — includes drop-in Input CST values for `Sony S-Log3 / S-Gamut3.Cine` and `Apple Log` too)
- **Working Color Space:** `DaVinci Wide Gamut (DWG) / DaVinci Intermediate`
- **Delivery Space:** `Rec.709 / Gamma 2.4` (export with `Rec.709-A` tag on macOS/iOS for Instagram color accuracy)
- **LUT:** `assets/color/warm_negative_film.cube`

---

## 1. Project Color Management Setup (Node-Based DWG Pipeline)

In **Project Settings → Color Management**:
- **Color science:** `DaVinci YRGB` *(keeps full per-node control over CSTs and LUT placement)*
- **Timeline color space:** `DaVinci WG / Intermediate`
- **Output color space:** `Rec.709 (Scene)` or `Rec.709 Gamma 2.4` *(if grading on Mac for Instagram/iPhone playback, enable `Use Mac Display Color Profiles for Viewers` and tag Delivery as `Rec.709-A`)*

---

## 2. Node Tree Architecture (Nodes 1–9 · Serial + Parallel)

```text
[Media In]
   │
   ▼
[Node 1: CST IN] ──► (Camera Space → DaVinci Wide Gamut / Intermediate)
   │
   ▼
[Node 2: EXPOSURE & CONTRAST] ──► (DWG Primary Offset / Contrast / Pivot / Soft Clip)
   │
   ▼
[Node 3: BALANCE & SPLIT TONE] ──► (Temp/Tint + LGG / HDR Wheels: Warm Highlights, Cool-Teal Shadows)
   │
   ├──────────────────────────┐  (Parallel Mixer — Alt+P)
   ▼                          ▼
[Node 4A: HSL / COLOR WARPER] [Node 4B: SKIN ANCHOR & COLOR SLICE]
 (Teal Blues, Olive Greens,    (Golden-Bronze Skin + Terracotta Red
  Ochre Yellows)                Density via Color Slice / HSV)
   │                          │
   └────────────┬─────────────┘
                ▼
[Node 5: FILMIC S-CURVE] ──► (Custom Curves: 5–8 IRE Lifted Black Toe + Compressed Highlight Roll-Off)
   │
   ▼
[Node 6: CST OUT / print film + warm negative film] ──► (DWG → Cineon Film Log → print LUT D65/D55, or DWG → Rec.709 + warm negative film @ 55–70%)
   │
   ▼
[Node 7: RESOLVE FX — GLOW (OFF by default)] ──► (Optional, only when the reference shot blooms)
   │
   ▼
[Node 8: RESOLVE FX — HALATION (OFF by default)] ──► (Keep practical lights clean)
   │
   ▼
[Node 9: RESOLVE FX — FINE FILM GRAIN] ──► (Very subtle texture; no vignette)
   │
   ▼
[Media Out]
```

*(For the supplied film-print sample match, keep Glow and Halation disabled and use restrained grain. The sample's warm natural light and teal-green shadows carry the look.)*

---

## 3. Exact Node-by-Node Parameters (Nodes 1 through 9)

### Node 1 — `CST IN` (Color Space Transform)
- **Tool:** `Resolve FX Color → Color Space Transform`
- **For iPhone 13 Pro Max (Standard Rec.709 SDR):**
  - Input Color Space: `Rec.709` | Input Gamma: `Rec.709` *(or `Rec.2020` + `Rec.2100 HLG` if shot in iPhone HDR/Dolby Vision)*
- **For Sony S-Log3 / S-Gamut3.Cine:**
  - Input Color Space: `Sony S-Gamut3.Cine` | Input Gamma: `Sony S-Log3`
- **For iPhone Apple Log:**
  - Input Color Space: `Rec.2020` | Input Gamma: `Apple Log`
- **Output (All Cameras):**
  - Output Color Space: `DaVinci Wide Gamut`
  - Output Gamma: `DaVinci Intermediate`
  - Tone Mapping Method: `None` (Log) or `Luminance Mapping` (if normalizing HDR HLG down to SDR)
  - Gamut Mapping Method: `Saturation Compression` (prevents neon blue/red LED clipping)

### Node 2 — `EXPOSURE & CONTRAST` (Primary Grading in DWG)
- **Tool:** `HDR Wheels → Global Exposure` + `Primaries Color Wheels`
- **Exposure:** Adjust `Global Exposure` (`-0.30` to `+0.30` stops) so middle grey/skin sits cleanly around `45–55 IRE` in Waveform.
- **Contrast:** `1.08` to `1.14` (moderate film density; `Pivot`: `0.336` in DWG middle grey).
- **Highlights / Shadows (Primaries):**
  - `Highlights`: `-12` to `-22` (protects sky clouds & bright windows before the print LUT)
  - `Shadows`: `+6` to `+12` (opens dense foliage/interior shadows smoothly)

### Node 3 — `BALANCE & SPLIT TONE`
- **Tool:** `Primaries Color Wheels` (`Temp`, `Tint`, `Lift / Gamma / Gain`) + `HDR Wheels` (`Shadow` / `Highlight`)
- **White Balance:** Neutralize harsh green LED or clinical blue smartphone casts first (`Temp`: `+150` to `+350` warm; `Tint`: `-2` to `+2` clean neutral, avoiding magenta).
- **Split-Toning (Wheel Directions):**
  - **Lift / Shadow Wheel:** Nudge subtly toward **7:30–8:00 o'clock (Cool Neutral → Deep Teal-Green)** — RGB delta approx `R: -0.015`, `G: +0.004`, `B: +0.008`.
  - **Gamma / Midtone Wheel:** Nudge gently toward **1:00–1:30 o'clock (Warm Golden-Bronze)** — RGB delta approx `R: +0.010`, `G: +0.004`, `B: -0.014`.
  - **Gain / Highlight Wheel:** Push subtly toward **1:30–2:00 o'clock (Warm Cream / Amber)** — RGB delta approx `R: +0.016`, `G: +0.008`, `B: -0.024`.

### Node 4A (Parallel) — `HSL / COLOR WARPER` (Tropical Film Hue Sculpting)
- **Tool:** `Color Warper` (6×6 or 12-point Hue-Sat Grid) + `Hue vs Hue / Hue vs Sat / Hue vs Lum` Curves
- **Blues / Cyans (Skies & Ocean):**
  - `Hue vs Hue`: Shift Cyan/Blue pin downward toward **deep teal / seafoam** (`-10°` to `-16°`).
  - `Hue vs Sat`: Pull upper sky Blue saturation down `-10%` to `-18%` (soft luminous film sky, zero electric smartphone blue).
  - `Hue vs Lum`: Pull deep Blue down `-8%` to `-14%` for rich ocean/twilight depth.
- **Greens (Foliage & Hills):**
  - `Hue vs Hue`: Shift Yellow-Green pin slightly toward **earthy olive** (`-6°`) and Pure Green slightly toward **deep emerald** (`+8°`).
  - `Hue vs Sat`: Reduce `-8%` to `-14%` (eliminates radioactive digital foliage).
  - `Hue vs Lum`: Reduce `-12%` to `-20%` for rich, velvety, moody tropical greens.
- **Yellows / Oranges:**
  - `Hue vs Hue`: Shift Yellow slightly toward **warm ochre / gold** (`-8°` toward orange).
  - `Hue vs Sat`: `+5%` to `+10%` subtle warmth (keep peak highlight yellow protected).

### Node 4B (Parallel) — `SKIN ANCHOR & COLOR SLICE` (Photochemical Density)
- **Tool:** `Color Slice` (Resolve 19+) *or* `HSV Saturation` (Right-click node → `Color Space → HSV`, disable Ch 1 & Ch 3, adjust Ch 2 Gain!)
- **Reds (Terracotta / Rust):**
  - `Color Slice → Red`: `Hue +4°` (warm rust/terracotta shift), `Density +0.20` to `+0.30`, `Sat +0.08`.
- **Skin Slice (Warm Golden-Bronze Anchor):**
  - `Color Slice → Skin`: `Hue -2°` (subtle golden warmth), `Density +0.12`, `Sat +0.05` (verify on Vectorscope that skin stays squarely on the Skin Tone Line!).
- **Overall Subtractive Density (`HSV` fallback if pre-Resolve 19):**
  - In HSV mode on Ch 2 (`Sat`): `Gamma 1.04`, `Gain 1.05` — gives authentic photochemical dye depth where richer colors darken slightly instead of glowing neon.

### Node 5 — `FILMIC S-CURVE` (film-print Sample Toe & Shoulder)
- **Tool:** `Custom Curves` (Enable `Editable Splines`, gang `Y` or `RGB`)
- **Curve Shape:**
  - **Starting curve (after contrast):** `0/0.025`, `0.18/0.15`, `0.50/0.50`, `0.72/0.71`, `0.82/0.75`, `0.90/0.79`, `0.96/0.82`, `1/0.84`.
  - Compress the upper stops after contrast so bright clouds, walls, and shirts stay below the white caption level. Keep the toe only slightly lifted; preserve natural contrast through the midtones.

### Node 6 — `CST OUT + print film / warm negative film`
Choose **Option A** (when using `warm_negative_film.cube` directly) or **Option B** (Resolve's own print-film LUT):
- **Option A — `warm_negative_film.cube` Pipeline (recommended):**
  1. `Node 6a (CST Out)`: `DaVinci Wide Gamut / DaVinci Intermediate` → `Rec.709 / Gamma 2.4` (`Tone Mapping: Luminance Mapping`, `Max Output Luminance: 100 nits`).
  2. `Node 6b (LUT)`: Apply **`warm_negative_film.cube`** → set `Key Output Gain` to **`0.78`**. Add warm highlights and green-blue shadows gently in Node 3; keep skin natural.
- **Option B — Resolve Print LUT Pipeline:**
  1. `Node 6a (CST Out)`: `DaVinci Wide Gamut / DaVinci Intermediate` → `Rec.709 / Cineon Film Log` (`Luminance Mapping: On`).
  2. `Node 6b (Print LUT)`: `Film Looks → Rec709 Kodak 2383 D60.cube` (the menu name in Resolve) (or `D55` for extra golden warmth / `D65` for cleaner ocean cyan).
  3. *(Optional Hybrid)*: Blend `warm_negative_film.cube` on a downstream node at **`Key Output Gain = 0.35`** to layer warm negative film's nostalgic amber warmth over print film's contrast curve!

### Node 7 — `RESOLVE FX: GLOW (film-print Sample Match)`
- **Tool:** `Resolve FX Light → Glow`
- **Starting Values:** `Off` for the supplied film-print reference look. Add only if a shot itself contains a bright practical light and the reference calls for bloom.

### Node 8 — `RESOLVE FX: HALATION`
- **Tool:** `Resolve FX Texture → Halation` *(Studio)*
- **Starting Values:** `Off` for the supplied film-print reference look; preserve real highlight edges without added red halos.

### Node 9 — `RESOLVE FX: FINE FILM GRAIN`
- **Tool:** `Resolve FX Texture → Film Grain`
- **Film Grain Starting Values:**
  - `Preset`: **`35mm 250D`** (daylight/golden-hour clips) or **`35mm 500T`** (night buses, satay stalls, blue-hour alleys)
  - `Grain Size`: `0.32–0.38`
  - `Grain Strength`: `0.08–0.14`
  - `Texture`: `0.35` | `Softness`: `0.25` | `Shadows`: `0.25` | `Highlights`: `0.10`.
- **Vignette:** `Off`. Keep the frame clean and let the natural light falloff remain visible.

---

## 4. Quick Scene-Adaptation Cheat Sheet

| Scene Type | Adjust in Node 2 (Exposure/Contrast) | Adjust in Node 3–4 (Color/HSL) | Adjust in Node 7–9 (Texture) |
| :--- | :--- | :--- | :--- |
| **Bright Beach / Ocean Daylight** | Pull `Global Exposure` `-0.25` to `-0.45`; protect highlights and retain detail in clouds | Shift Cyan/Blue gently toward seafoam teal; keep the sky soft and skin golden-bronze | Fine grain only (`0.08–0.14`); Glow and Halation off |
| **Dense Jungle / Overcast Shade** | Lift shadows just enough to retain leaf and face detail; keep the black toe lightly raised | Move yellow-greens toward olive and greens toward deep emerald; hold natural foliage saturation | Fine grain only; no vignette, Glow, or Halation |
| **Warm Indoor / Sunset / Night Street** | Protect practical lights; keep shadows rich without crushing them | Keep tungsten warm and shadow split subtly teal-green; prevent orange clipping | Fine grain only; no added bloom or vignette |
