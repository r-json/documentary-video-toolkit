# Unified Cinematic Editorial Documentary Production & GitHub Workflow

This repository hosts a multi-film broadcast-caliber documentary production system governed by **10 Non-Negotiable Production Rules** — codified in [`AGENTS.md`](./AGENTS.md), orchestrated by [`.agents/skills/documentary-production/SKILL.md`](./.agents/skills/documentary-production/SKILL.md), and programmatically enforced by [`tools/validate_film_build.py`](./tools/validate_film_build.py).

Every film lives in its own isolated, sequentially numbered directory (`film_01`, `film_02`, `film_03`, ...).

---

## 1. Canonical Repository & Project Directory Tree

```text
<your-project>/
├── AGENTS.md                               # Single Source of Truth (10 Non-Negotiable Rules)
├── WORKFLOW.md                             # End-to-end production & GitHub workflow (this file)
├── docs/
│   └── motion_capability_matrix.md             # Layered Motion Stack Matrix
├── assets/
│   ├── color/                              # Canonical color grading pipeline (NO generated LUTs)
│   │   ├── film_print_grade.py                   # build_film_print_grade(input_label, output_label, lut_path)
│   │   ├── make_luts.py                    # Generates both LUTs from a formula
│   │   ├── warm_negative_film.cube         # Primary 3D LUT
│   │   ├── print_film_emulation.cube        # Companion Film-Print LUT
│   │   └── warm_film_node_tree.md
│   ├── fonts/                              # Tracked verified static cinema serif fonts & editorial font pack
│   │   ├── CormorantGaramond-Medium.ttf
│   │   ├── CormorantGaramond-SemiBold.ttf
│   │   ├── EBGaramond-Medium.ttf
│   │   ├── LibreBaskerville-Regular.ttf
│   │   └── editorial/                      # editorial display & newsroom fonts (Instrument Serif, Playfair, Libre Franklin, DM Sans, IBM Plex Mono)
│   ├── textures/                           # Six baked paper textures for the layered engine
│   └── maps/                               # Offline Natural Earth global vector cartography
│       ├── ne_110m_countries.geojson
│       └── world_countries_110m.topojson
├── tools/
│   ├── validate_film_build.py              # Mandatory programmatic pre-render & master validator gate
│   ├── build_score.py                      # Cue sheet -> music + tactile effects stems, with written bridges
│   ├── music_analysis.py                   # Measures movements, drops and dynamics of a score
│   ├── test_craft_checks.py                # Self-test for validator checks 13-15
│   └── ensure_cinema_fonts.py              # Verifies / copies static cinema serif fonts
├── scripts/
│   ├── new_film.py                         # Sequential film_XX auto-scaffolder
│   ├── analyze_reference_videos.py                # Reference video pacing/structure analyzer
│   └── fetch_public_domain_music.py                   # Royalty-free cinema score pack fetcher
├── .agents/skills/
│   ├── documentary-production/           # MASTER ORCHESTRATOR (10 Rules + modular references)
│   ├── documentary-scriptwriting/                  # Sub-Skill: Step 1 Auto-Scripting & Production Blueprints
│   ├── editorial-art-direction/                  # Sub-Skill: Immersive Live-Clip Titles, Editorial Taste & Anti-AI Simplicity Gate
│   ├── layered-motion-engine/                   # Sub-Skill: Layered 3D / 12 fps Motion Engine & QA Gate
│   ├── color-grading/                    # Sub-Skill: Canonical assets/color/ Pipeline & Color Proof
│   ├── footage-editing/                   # Sub-Skill: Footage Indexing, Culling & Assembly Helpers
│   ├── youtube-launch-kit/                 # Sub-Skill: Post-Approval YouTube Metadata, Thumbnails & 9:16 Teasers
│   └── new-film/                           # Thin /new-film command entry router -> documentary-production
└── film_XX/
    ├── raw_clips/                          # Raw videos & photos (gitignored; .gitkeep tracked)
    ├── audio/
    │   ├── voiceover/                      # Raw VO & cleaned vo_master.wav (gitignored; .gitkeep tracked)
    │   ├── music/                          # Project score stems (gitignored; .gitkeep tracked)
    │   ├── sfx/                            # Tactile micro-SFX (gitignored; .gitkeep tracked)
    │   └── music_credits.md
    ├── scripts/                            # narration_script.md, production_blueprint.md, cinema_grammar_blueprint.md
    ├── subtitles/                          # Locked theatrical serif subtitles (.srt / .ass)
    ├── project/
    │   ├── scripts/                        # Project assembly, motion compositor & render scripts
    │   ├── timelines/                      # final_edit_plan.json, footage_manifest.json, clip_usage_audit.json, vo_master_transcript.json
    │   ├── motion/                         # Rendered 1080p/24fps editorial motion graphics assets (gitignored media)
    │   ├── fonts/                          # Local copy of verified cinema serif fonts (.gitkeep tracked)
    │   └── qc/                             # Contact sheets, motion strips, qc_color_proof.jpg, vo_cleanup_audit.md, validation_report.json
    ├── exports/                            # Preview reels, still frames & final masters (gitignored; .gitkeep tracked)
    └── launch_kit/                         # Post-approval YouTube metadata, editorial thumbnails & 9:16 teasers/Shorts
```

---

## 2. Step-by-Step End-to-End Production Pipeline (Rules 1–10)

### Step 0 — Automatic Sequential Project Scaffolding (Rule 1)
Never mix or overwrite assets in an existing `film_XX/` folder. Always scaffold fresh from repo root:
```bash
python3 scripts/new_film.py [optional_short_slug]
```
`new_film.py` increments the highest `film_XX` folder, creates the full isolated tree with `.gitkeep` anchors, and copies verified static serif fonts from `assets/fonts/` into `film_XX/project/fonts/`.

### Step 1 — Mandatory Place Research, Automatic High-Production Documentary Scriptwriting & Blueprints (Rule 2)
**MANDATORY BEFORE RECORDING OR EDITING:** Whenever the user initiates a new film (topic, rough prompt, life event, or raw footage folder), invoke `.agents/skills/documentary-scriptwriting/SKILL.md` to execute:
1. **Verified Place Research & Live-Talk Footage Scan (Journalistic Substance + Real Presence):** Research the real, verified history, urban planning, architecture, culture, economics, and hidden stories behind the exact places featured — AND when raw videos already exist, review `inspect_footage.py` speech transcripts to curate **substantial live in-camera talking moments** (honest reactions, on-the-ground observations, real insights — cutting empty filler/rambling) so the script reserves dedicated `[LIVE IN-CAMERA TALK — ZERO VO]` spaces for the filmmaker to speak naturally on camera.
2. **`film_XX/scripts/narration_script.md`** — Teleprompter-ready, 100% English voiceover script with natural breath/pause cues, opening with an irresistible **first-10-seconds Cold Open hook**, weaving **3 Layers** (*Verified Place History & Context* → *Ground-Level Authenticity & Sensory Presence* → *"New Lens" Personal Reframing*) in a candid 1 AM conversational voice (zero "see-say", zero AI clichés, zero flat chronological traveloguing).
3. **`film_XX/scripts/production_blueprint.md`** — Full director's beat sheet including the **Verified Place Research & Historical Context Dossier**, act-by-act Mode A (Verité) / Mode B (Musical) / Mode C (VO) map, dynamic pacing plan, and **every planned editorial motion-graphics sequence + tactile micro-SFX cue** baked in from the start.
4. **`film_XX/scripts/cinema_grammar_blueprint.md`** *(mandatory whenever a reference/inspiration video is provided)* — Frame-by-frame deconstruction (ASL curve, cut motivations, J/L-cut timing, sound dynamics, `match-video-style` / `re-edit` motion grammar).

### Step 2 — 100% Footage Indexing, Ruthless Curation & Rule 10 Location Alignment (Rules 3 & 10)
1. Index 100% of raw videos and photos in `film_XX/raw_clips/` into `film_XX/project/timelines/footage_manifest.json` (`inspect_footage.py`) and visually inspect keyframes/contact sheets.
2. **Zero Clip Recycling:** Every unique raw clip may be used **AT MOST ONCE** across the entire film (max `1` explicitly tagged `CALLBACK` between Cold Open and Outro; `duplicate_count == 0` in `clip_usage_audit.json`).
3. **Ruthless Curation (Best Shots Only — NO Quota Trap):** Never pad the timeline with shaky, blurry, or redundant footage to hit a utilization percentage. Select only visually strong, composed, compelling shots.
4. **100% Rule 10 Location & Visual Context Alignment:** Dual-verify chronological metadata + visual keyframes for every filmed clip and tag every non-black filmed shot in `final_edit_plan.json` with `"location_tag"`, `"expected_location"`, and `"visual_verified": true`.

### Step 3 — Raw Voiceover Cleanup & Mandatory Re-Transcription Verification (Rule 5)
1. Transcribe raw VO at word level (`faster-whisper` large-v3 / `whisperx`, `condition_on_previous_text=False`, `vad_filter=False`) and align line-by-line to `narration_script.md`.
2. Delete EVERY stumble, misread, false start, stutter, repeated phrase, and weaker retake; retain ONLY the single cleanest delivery per sentence.
3. De-click/de-plosive gently and bridge splices with **`25ms–60ms` cosine crossfades** + extracted clean room tone.
4. Export standalone `film_XX/audio/vo_master.wav`, **re-transcribe `vo_master.wav` itself** into `film_XX/project/timelines/vo_master_transcript.json`, confirm **`repeated_sentence_count == 0`**, **`false_start_count == 0`**, **`duplicate_4gram_count == 0`**, and write **`film_XX/project/qc/vo_cleanup_audit.md`**.

### Step 4 — Manual-Fidelity Editorial Art Direction & Layered Motion Graphics (Rule 4)
Delegate to **`.agents/skills/editorial-art-direction/SKILL.md`** + **`.agents/skills/layered-motion-engine/SKILL.md`** (`docs/motion_capability_matrix.md`):
- **MANDATORY PRE-ANIMATION EDITORIAL REFERENCE STUDY:** Before coding ANY animation, study `.agents/skills/editorial-art-direction/references/explainer_graphics_reference.md` and the closest matching sequence in **`reference_videos/editorial_explainers/`** frame-by-frame so every graphic strictly replicates Broadcast editorial design, typography placement, negative space (`70%+`), and After Effects kinetic physics (`280–380ms` invisible baseline mask reveals, hard rhythmic headline cuts with `1.00→1.02` micro-creep, `2px` white map spotlight rings + outer dim + `0.33s` snap-magnify, crisp `#F7F7F5`/`#E6E6E2`/`#555B60` data grounds with short soft contact shadows, and simple big pure-white editorial titles sitting directly on top of live filmed clips).
- **Build in the layered engine** (`.agents/skills/layered-motion-engine/engine/`) to the [animation bible](./.agents/skills/documentary-production/references/layered_motion_guide.md): pick a look, real Z-depth, words fixed to surfaces, 12 fps poses, a camera that never stops. One hero scene first, then storyboard, 360p draft, side-by-side critique, master.
- Deploy bespoke code-rendered `1080p/24fps` motion graphics **liberally across the entire film** (Playwright/Chromium HTML5/CSS/SVG/Canvas/WebGL or Remotion with verified `@font-face` fonts from `assets/fonts/editorial/` — **ZERO FFmpeg `zoompan`**, **ZERO childish cartoon SVGs**, **ZERO fake tilted dark-desk AI templates**, **ZERO TikTok/karaoke/emoji/template-app slop**):
  - Tactile archival matte paper/desk boards with `12fps` posterized grain (`≤ 0.04` amplitude) and multi-pass shadows
  - Layered 2.5D multi-photo collages, photo walls, film strips, and `rembg`/SAM2/RVM foreground cutouts with parallax & text-behind-subject reveals
  - Animated documents, emails, boarding passes, receipts, messages, articles & UI breakdowns with cubic-bezier camera drift, `mix-blend-mode: multiply` highlighter sweeps & synced paper/marker/shutter micro-SFX (`±1 frame`)
  - **Historical Explainer Animations (Mandatory on History Beats):** Whenever narration unpacks verified place history, urban evolution, policy, architecture, or cultural origins, build dedicated fact-locked explainer animations — `HistoricalTimeline` era scrubs, `HistoricalMapEvolution` (shifting borders, trade routes, reclamation, transit growth on `assets/maps/`), `ArchivalDocumentReveal` (newspapers, treaties, blueprints with highlighter sweeps), `PastVsPresentSplit` (then-vs.-now visual contrast), `UrbanSystemExplainer` (animated architectural/policy/economic diagrams), and `CutoutHistoricalStaging` (2.5D parallax collages). Never leave generic B-roll wallpaper over historical storytelling.
  - Global Natural Earth vector maps (`assets/maps/`), animated travel routes & zoom-ins, timelines, comparison split-screens, editorial data/system diagrams, visual metaphors, bespoke chapter openers, and tactile match-cut graphic bridges
  - Graphics posed at 12 fps (15 in a 30 fps film), **no motion blur on graphics or text** (a short blur is allowed only across a tracking transition)
- **Mandatory Art-Director QA Gate:** Generate `8fps` contact sheets + `10fps` motion strips via `.agents/skills/layered-motion-engine/scripts/motion_qa_sheet.py` and verify **`≥ 8/10` on all 10 dimensions** of our Art-Director Review Rubric before merging into the timeline.

### Step 5 — Canonical Color Pipeline, 3-Mode Pacing, Silky Audio & Cinema Serif Subtitles (Rules 6 & 7)
- **Color (`.agents/skills/color-grading/SKILL.md`):** Directly invoke `assets/color/film_print_grade.py` (`build_film_print_grade`) + `assets/color/warm_negative_film.cube`. NO LUT generation, NO reference color matching, NO stacked competing creative filters. Apply minimal technical HDR→Rec.709 tone-mapping and gentle pre-exposure/WB prep *only* on severely flawed clips prior to `build_film_print_grade`. Export **`film_XX/project/qc/qc_color_proof.jpg`** (6 core scenes).
- **Anti-Boring 3-Mode Pacing:** Alternate **Mode A (Verité)**, **Mode B (Musical)**, and **Mode C (VO + Editorial Motion Graphics)** targeting `~35%–48%` breathing space, contrasting kinetic **`0.8s–2.2s`** cuts with earned **`4.5s–7.5s`** emotional holds (zero flat monotonous pacing).
- **Silky Audio Engineering:** Per-clip `80–100 Hz` HPF + gentle `afftdn`, continuous seamless scene ambience beds across every scene, mandatory **`300ms–750ms` constant-power crossfades** (`qsin`/`tri`) + **`0.5s–1.8s` J/L-cuts** across every clip boundary (zero 0ms hard cuts), synced tactile micro-SFX on every graphic/transition, dynamic multi-movement score, two-pass `loudnorm` (`I=-14.0 LUFS`, `TP=-1.8`, `LRA=11`) → final master **`-14.0 LUFS (±1.0)`** & **`<= -1.0 dBTP`**.
- **Living Score & Tactile Sound:** write `project/timelines/music_cues.json` (energy arc, moods, a bridge into every cue, drops), then `python3 tools/build_score.py` for `audio/stems/music.wav` and `sfx.wav`. See [dynamic_music_architecture.md](./.agents/skills/documentary-production/references/dynamic_music_architecture.md).
- **Cinema Serif Subtitles:** 100% word-for-word locked to `narration_script.md`, verified static `Cormorant Garamond Medium` (`assets/fonts/` via `fontsdir=`, zero sans-serif fallback), `#F3EFE6`, sentence case, `3.6%–4.0%` frame height, bottom safe zone `8%–10%`, soft diffused drop shadow ONLY, zero boxes/strokes/karaoke, completely absent during Mode A/B/silent holds.

### Step 6 — Mandatory Pre-Render Validation & User Sign-Off Gate (Rule 8)
Before exporting ANY full final video:
1. Run the executable validation gate (hard-fails on any violation):
   ```bash
   python3 tools/validate_film_build.py \
     --film-dir film_XX \
     --script film_XX/scripts/narration_script.md \
     --subtitles film_XX/subtitles/<locked>.ass \
     --audio film_XX/exports/preview_reel.mp4 \
     --vo-master film_XX/audio/vo_master.wav \
     --vo-transcript film_XX/project/timelines/vo_master_transcript.json \
     --render-script film_XX/project/scripts/<renderer>.py \
     --require-previews \
     --json-report film_XX/project/qc/validation_report.json
   ```
2. **STOP & PRESENT FOR USER SIGN-OFF:**
   - Full **Validator PASS report** + **`clip_usage_audit.json`** summary
   - **`vo_cleanup_audit.md`** + standalone **`film_XX/audio/vo_master.wav`** (`0` retakes/repeats)
   - **`qc_color_proof.jpg`** (6 core scenes) + **30–45s rendered preview reel** demonstrating layered editorial motion sequences, kinetic montage with silky crossfaded audio + continuous ambient bed, and cleaned VO-to-Verité transition with canonical color & Cormorant Garamond serif subtitles.
3. Only after user sign-off, render full clean + subtitled masters into `film_XX/exports/` and re-run `tools/validate_film_build.py --film-dir film_XX --audio film_XX/exports/<final_subtitled>.mp4`.

### Step 7 — Post-Approval YouTube Launch & Multi-Platform Distribution Kit (`youtube-launch-kit`)
**TRIGGERED ONLY AFTER USER APPROVES THE FINAL MASTER FOR UPLOAD:** Delegate to `.agents/skills/youtube-launch-kit/SKILL.md` to generate `film_XX/launch_kit/`:
1. **`youtube_metadata.md`:** 5 ranked documentary titles, complete description with **exact `00:00` YouTube chapters** computed from `final_edit_plan.json` + **verified music credits** from `music_credits.md`, copy-paste SEO tags (`<= 480` chars), and clean hashtags.
2. **`thumbnail/`:** Behance/editorial documentary `1280×720` YouTube thumbnail (+ optional A/B variant for YouTube Test & Compare) built from the best graded hero frame + mandatory **`thumbnail_two_scale_qc.jpg`** (mobile `168px` + desktop `320px` + full `1280px` inspection).
3. **`teasers/`:** 3 distinct `1080×1920` 9:16 cross-platform teasers (**Historical Curiosity Hook**, **Cinematic "New Lens" Mood**, **Playful / Live-Talk Personality**) ready for TikTok, Instagram Reels, and staggered YouTube Shorts, **PLUS 1 dedicated YouTube Shorts "Related Video" Bridge cut** tailored to YouTube's clickable Related Video pill.
4. **`social_captions.md`:** Platform-native captions, titles, and hashtags for TikTok, Instagram Reels, and YouTube Shorts for every teaser.

---

## 2B. Global Invocation Template

Copy, fill the brackets, send. Works for a whole film, one act, or a standalone reel.

```text
LAYERED MOTION ENGINE: [film_01_<slug> | new film: <topic> | reel: <topic>, <seconds>]
LOOK: [1 B&W Archival | 2 Colour Collage | 3 Colour Print | 4 Paper-Cut Diorama | 5 Full 3D]  (per act: Act 1 = 4, Act 3 = 1)
MATERIALS: [cream cotton paper, torn white edges, charcoal ink]   ACCENT: [#D64531]
MUSIC ARC: [curious > kinetic > curious > intimate > silence > payoff]
SILENCE BEFORE: ["<the exact line that must land>"]
SCOPE: [motion only | score only | full rebuild]   STOP AT: [hero scene | low-res rough cut | final master]
Follow AGENTS.md, layered_motion_guide.md and dynamic_music_architecture.md.
Lock voice timing first, one visual job per sentence, show me your side-by-side critique, pass the validator.
```

A film cut at 30 fps poses graphics at 15; the engine does this by itself. A reel in 9:16 needs its own scene layout: the engine draws 1920×1080 today, so vertical reels are framed from that.

---

## 3. Safe Git & GitHub Policy (Rule 9)

- **Tracked:** `AGENTS.md`, `WORKFLOW.md`, `docs/`, `.agents/skills/`, `tools/`, `scripts/`, `assets/fonts/`, `assets/color/`, `assets/maps/`, `assets/textures/`, `narration_script.md`, `production_blueprint.md`, `cinema_grammar_blueprint.md`, locked `.srt`/`.ass` subtitles, edit plans, manifests, `clip_usage_audit.json`, FCPXML, QC reports/contact sheets, `music/credits_and_licenses.md`, and `.gitkeep` anchors.
- **Ignored (100MB-safe):** `*.mp4`, `*.mov`, `*.mkv`, `*.wav`, `*.flac`, `*.mp3`, `*.aiff`, `film_*/raw_clips/*`, `film_*/audio/voiceover/*`, `film_*/exports/*`, `film_*/project/fonts/*`, `work/`, `reference_videos/`, `.venv/`, caches.
- **Commit & Push:** Stage tracked changes after every milestone with conventional commits (`feat(film_XX): ...`, `refactor(system): ...`, `chore(skills): ...`). Push only when the project owner asks.
