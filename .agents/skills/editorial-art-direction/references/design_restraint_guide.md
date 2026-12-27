# Anti-AI Editorial Design & real broadcast editorial Visual Craft Bible

This specification defines **why newsroom-grade motion design looks effortlessly professional** — and enforces concrete rules eliminating generic, childish, AI-generated aesthetics across every title, historical explainer, and graphic.

---

## 1. Verified Editorial Typography System (`assets/fonts/editorial/`)

**NEVER rely on system/browser default fonts.** Always embed local static `.ttf` files via `@font-face` using absolute `file://` URLs:

| Role | Verified Font File | Exact editorial / Editorial Use |
| :--- | :--- | :--- |
| **Prestige Editorial Display Serif** *(Harriet Display twin)* | `assets/fonts/editorial/InstrumentSerif-Regular.ttf`<br>`assets/fonts/editorial/InstrumentSerif-Italic.ttf`<br>`assets/fonts/editorial/PlayfairDisplay-Bold.ttf` | Big immersive opening titles directly over live clips, dramatic historical years (`1949`), evocative pull-quotes, editorial chapter titles. |
| **American Journalistic Grotesque** *(Balto / Franklin Gothic twin)* | `assets/fonts/editorial/LibreFranklin-Medium.ttf`<br>`assets/fonts/editorial/LibreFranklin-Bold.ttf`<br>`assets/fonts/editorial/LibreFranklin-ExtraBold.ttf` | Crisp editorial headlines, bold minimalist map/city labels, clean data callouts, sharp split-screen headers (`THEN` / `NOW`). |
| **Clean Editorial Sans** | `assets/fonts/editorial/DMSans-Medium.ttf`<br>`assets/fonts/editorial/DMSans-Bold.ttf` | Secondary captions, chart axis labels, concise timeline descriptions. |
| **Archival Newsroom Monospace** | `assets/fonts/editorial/IBMPlexMono-Regular.ttf`<br>`assets/fonts/editorial/IBMPlexMono-Medium.ttf` | Tiny tracked dates, coordinates (`25.0330° N`), source citations, timeline tick marks (`letter-spacing: 0.12em`). |
| **Cinema Subtitles ONLY** | `assets/fonts/CormorantGaramond-Medium.ttf` | Locked bottom-center narration subtitles (`#F3EFE6`, sentence case, soft drop shadow only — never mixed into messy overlay boxes). |

### Typographic Personality Rules (Instant Elevation Over AI Slop)
- **Extreme Scale Contrast:** Pair a **massive** focal display element (`110–180px` `Instrument Serif` title or year) with a **whisper-quiet** supporting label (`16–20px` tracked `IBM Plex Mono` or `Libre Franklin`) — never make everything medium-sized `36px`!
- **Editorial Pairing:** Mix **Serif + Italic emphasis** inside a single headline (e.g., `The City That` *`Refused`* `to Disappear` using `InstrumentSerif-Regular` + `InstrumentSerif-Italic`) for instant human magazine-cover personality.
- **Line-Height & Tracking Discipline:** Display headlines stay tight (`line-height: 0.94–1.05`, `letter-spacing: -0.02em`); small mono/caps stay airy (`letter-spacing: 0.12–0.18em`).

---

## 2. Opening Title Sequences — real broadcast editorial vs. AI-Slop Comparison

| Element | ❌ BANNED (AI-Generated Template Look) | ✅ REQUIRED (real broadcast editorial / Cinema Opener) |
| :--- | :--- | :--- |
| **Background** | Cuts to a synthetic fake paper/charcoal background card with fake dot grids, corner brackets, and vignette box. | **Stays 100% inside the real living filmed clip** (moving street, train window, skyline, water, human scene with crisp nat sound/score). |
| **Layout** | Stacked badge pill + divider line + icon + subtitle box + frame border. | **ONE bold, simple, generous editorial title directly on top of the clip** (or masked behind foreground architecture/subject). |
| **Typography** | Generic sans-serif, medium size, heavy black drop shadow or neon outline. | Large `Instrument Serif` or `Libre Franklin ExtraBold` in `#F6F4EF`, clean alignment, confident negative space, zero heavy borders. |
| **Motion** | Bouncy pop-in, glitch flash, or cheesy zoom-out card. | Crisp `clip-path` upward mask reveal (`420ms`, `easeOutExpo`) or restrained dissolve breathing naturally with the shot. |

---

## 3. Designing Animations With Restraint, Simplicity & Personality

### The 5 Laws of Non-AI Motion Design
1. **Real Assets Only — Zero Childish Drawn Cartoons:**
   - **NEVER** draw fake cartoon houses, stick figures, cartoon planes, cheesy icons, or crude SVG illustrations.
   - Build historical explainers and diagrams exclusively from **real photography, real filmed clips, real archival documents/newspapers, real Natural Earth vector coastlines (`assets/maps/`), clean `1px` typographic rules, simple geometric data bars/lines, and bold editorial type**.
2. **One Clean Idea Per Screen (`>= 40%` Negative Space):**
   - If a screen tries to show a map, a timeline, 4 photos, 3 text boxes, and 2 arrows at once, it instantly looks like AI vomit.
   - Show **ONE bold visual idea at a time**, let it breathe, then cut crisply to the next beat.
3. **One Disciplined Color Palette Per Film:**
   - Base: Pure editorial charcoal (`#121316`) OR crisp warm newsprint (`#F5F2EB`) OR live graded footage.
   - Text: `#F6F4EF` / `#141518`.
   - Accent: Pick **ONE** signature editorial color for the entire film (e.g., *Editorial Ochre* `#E5B84B`, *Vermilion* `#C8432E`, *Cobalt* `#2A5C8A`) and use it ONLY to direct the viewer's eye to the single focal highlight (one highlighter swipe, one route line, one key year).
4. **Live-Footage Integration (Overlay Over Video > Fake Fullscreen Slide):**
   - Wherever possible, composite clean minimal editorial typography, thin timeline scrubbers, subtle highlighter bars, or clean side-by-side splits **directly on top of or alongside real filmed clips** so the documentary stays visually alive and tactile instead of cutting away to sterile synthetic slides.
5. **The "Would This Air on Broadcast?" Kill Switch:**
   - During contact-sheet QA, be brutally honest. If an animation looks stiff, childish, over-decorated, generic, or AI-generated: **delete the clutter, tighten the typography, or replace it with clean bold type over a stunning real clip.** Restraint and taste always win over spectacle.
