# Agent Instructions (`AGENTS.md`)

**SINGLE SOURCE OF TRUTH:** All AI agents, directors, scriptwriters, editors, motion designers, colorists, and build scripts operating in this repository MUST strictly enforce the **10 Non-Negotiable Cinematic Editorial Documentary Rules** below on every future film project (`film_01`, `film_02`, ...). Violations are **build-blocking** in `tools/validate_film_build.py`.

---

## RULE 1: Automatic Sequential Project Scaffolding (Strict Isolation)
1. **NEVER overwrite, mix, or dump new film assets into an existing `film_XX` folder.**
2. Whenever a new film project begins, **automatically detect the highest existing `film_XX` directory** (matching `^film_(\d+)`) and increment by `1` (`film_02`, `film_03`, `film_04`, or `film_XX_<short_slug>`).
3. Scaffold directly from the repo root:
   ```bash
   python3 scripts/new_film.py [optional_short_slug]
   ```
4. Required directory tree inside every `film_XX/`:
   - `raw_clips/` — all raw videos & photos (`.gitkeep` tracked)
   - `audio/` — `voiceover/` (raw VO & cleaned `vo_master.wav`), `music/`, `sfx/` (`.gitkeep` tracked)
   - `scripts/` — auto-drafted **`narration_script.md`**, **`production_blueprint.md`**, and Phase 0 **`cinema_grammar_blueprint.md`** (whenever a reference video is supplied)
   - `subtitles/` — locked `.srt` and `.ass` subtitle files
   - `project/` — `scripts/` (render/assembly/motion code), `timelines/` (edit plans, manifests, `clip_usage_audit.json`, FCPXML), `fonts/` (verified cinema serif `.ttf`/`.otf`), `motion/` (rendered compositor assets), `qc/` (contact sheets, motion strips, color proof, VO audit, validation reports)
   - `exports/` — preview reels, still frames & final rendered masters (`.gitkeep` tracked)
   - `launch_kit/` — *(generated ONLY after user approves final edit)* YouTube metadata (`youtube_metadata.md`), platform captions (`social_captions.md`), editorial YouTube thumbnails (`thumbnail/`), and 9:16 teasers + YT Shorts bridge (`teasers/`, `.gitkeep` tracked)

---

## RULE 2: Mandatory Automatic High-Production Documentary Scriptwriting & Phase 0 Blueprints (Step 1)
1. **AUTOMATIC SCRIPT & BLUEPRINT GENERATION (MANDATORY STEP 1 FOR EVERY NEW FILM):**
   - Whenever the user starts a new film with a topic, rough prompt, life event, or raw footage folder, agents MUST automatically draft a complete, broadcast-caliber documentary script **BEFORE recording or editing begins** (delegating to `.agents/skills/documentary-scriptwriting/SKILL.md` and `.agents/skills/documentary-production/references/documentary_scriptwriting_guide.md`), saving **BOTH**:
     - **`film_XX/scripts/narration_script.md`** — Clean, teleprompter-ready English voiceover script with natural breath/pause cues for the user to record.
     - **`film_XX/scripts/production_blueprint.md`** — Full director's beat sheet mapping every act, **Mode A (Verité)** scene, **Mode B (Musical)** sequence, **Mode C (VO)** beat, and **EVERY planned editorial motion-graphics sequence + micro-SFX cue**.
   - **Mandatory Voice & Formula (Journalistic Substance × Editorial Architecture × Personal Retrospective Heart):**
     - **Mandatory Place Research & Historical Depth (Step 1A — Before Writing):** Before drafting a single line of narration, actively research the **real, verified history, urban design, culture, economics, and hidden backstories** of the exact places featured in the film (using verified sources — NEVER invented trivia or Wikipedia copy-paste). Record verified facts and sources in `film_XX/scripts/production_blueprint.md` so every film teaches viewers something genuine and unforgettable about the place.
     - **The 3-Layer Documentary Weave (History → Authenticity → New Lens):** Never isolate personal feelings from place, and never dump dry history as disconnected trivia. Weave three layers continuously:
       1. *Verified History & Context* — What shaped this place (events, architecture, policy, trade, resilience, scars)?
       2. *Ground-Level Authenticity & Sensory Presence* — How authentic does this place feel right now on the street, in its textures, contradictions, smells, sounds, and everyday people?
       3. *The "New Lens" Personal Reframing* — How does *knowing* that history fundamentally change the way you see what is standing in front of you — and how does it shift how you feel as a person?
     - **Editorial Documentary Architecture:** Open with a gripping **Cold Open hook in the first 10 seconds** planting an irresistible curiosity gap or emotional tension; build a multi-act narrative arc with escalating realizations, sharp contrasts, concrete sensory details, structural "aha" turns, and an unforgettable closing thesis.
     - **Deeply Personal Retrospective Angle:** Never sound like a cold textbook, generic travelogue, or stiff AI essay. Write from genuine lived perspective — inner monologue, self-deprecating honesty, vulnerability, late-night conversational cadence (*"telling a close friend at 1 AM"*), and hard-earned personal takeaways connecting a specific place's story to a bigger human truth.
     - **Substantial Live In-Camera Talk & Playful Personality Integration (Give Space to Real On-Camera Moments):** Whenever raw footage already exists before scripting, scan and transcribe ALL clips with human speech (`inspect_footage.py`) FIRST. Identify moments where the filmmaker is **talking live, reacting, or being genuinely funny/playful in the environment** — apply a **Personality & Substance Filter** (KEEP candid insights, honest reactions, AND playful/funny moments, banter, laughter, or goofy lived memories that add unmistakable human warmth and personality to the place; CUT only dead logistical filler like *"testing mic"* / empty rambling / wind-ruined mumbling). Explicitly carve out dedicated **`[LIVE IN-CAMERA TALK — <clip_id> — ZERO VO]`** spaces directly inside `narration_script.md` and `production_blueprint.md` so studio VO hands off cleanly into live speech without talking over it or repeating what was already said on camera.
     - **Motion-First Script Conception:** Write the script *with* visual/editorial opportunities baked in — turning researched history, geography, architecture, and contrast directly into maps, historical timelines, archival document reveals, 2.5D photo collages/cutouts, comparison split-screens, and system/data diagrams so script, journalism, and motion graphics elevate each other like a flagship editorial documentary.
     - **Strict Writing Bans:** ZERO "see-say" narration (never describe literally what is already obvious on screen), ZERO dry textbook/Wikipedia lecture dumps untethered from human feeling, ZERO hollow AI clichés/corporate buzzwords (*"Welcome back to my channel"*, *"In today's fast-paced world"*, *"Little did I know"*, *"testament to"*, *"tapestry"*), ZERO flat chronological *"and then I went here, and then I ate this"* diary narration.
2. **Mandatory Frame-by-Frame Reference Deconstruction (Whenever a Reference Video Is Provided):**
   - Analyze any inspiration video **frame by frame and sequence by sequence** (including `match-video-style` / `learn-motion-references` burst sheets and `re-edit` CV trajectory/easing forensics) BEFORE cutting a single clip.
   - Save **`film_XX/scripts/cinema_grammar_blueprint.md`** documenting shot-length cadence (ASL curve across Cold Open, Body, Climax, Outro), cut motivations, J/L-cut timing, nat sound vs. music dynamics, motion-graphic grammar, and emotional arc.

---

## RULE 3: Zero Clip Recycling & Ruthless Curation (Best Footage Only — No Quota Trap)
- Before editing, **index 100% of video and photo files** in `film_XX/raw_clips/` into `film_XX/project/timelines/footage_manifest.json` (visually inspecting keyframes — never editing blind).
- **HARD LIMIT:** Every unique raw clip/segment may be used **AT MOST ONCE** across the entire film.
  - **Maximum 1 intentional thematic callback** between Cold Open and Outro is permitted and MUST be explicitly tagged `CALLBACK` (`"callback": true` or `"tag": "CALLBACK"`).
- **RUTHLESS CURATION (KILL BORING FILLER — ZERO QUOTA TRAP):**
  - There is **NO minimum raw-clip utilization percentage quota**. Never pad the timeline with shaky, blurry, redundant, or mediocre footage just to hit a quota.
  - Curate **best shots only** — only visually compelling, stable, well-composed footage earns screen time.
- Generate and preserve **`film_XX/project/timelines/clip_usage_audit.json`** proving total available clips, total usable clips, total unique clips used, curated ratio, and **`duplicate_count == 0`**.

---

## RULE 4: ALL-OUT High-Craft Editorial Documentary Motion Graphics (Layered 3D Engine, Zero Zoompan, Zero TikTok Slop)
- **THE NEW STANDARD — STOP HOLDING BACK:**
  - Do **NOT** restrict motion graphics to just 1 or 2 token moments. Go **ALL-OUT** with bespoke, code-rendered **editorial documentary motion graphics** deployed liberally across the ENTIRE film wherever they heighten curiosity, visualize a feeling, explain a contrast, reveal geography/time, break down a system, or keep visual momentum electric.
  - Route **ALL** editorial motion graphics, photo animations, documents, maps, timelines, and diagrams through our integrated **Editorial Motion Stack** (`.agents/skills/layered-motion-engine/SKILL.md` & `docs/motion_capability_matrix.md`):
    1. **Layered engine** (`engine/`): 3D scene, 12 fps poses, five looks, tracking transitions, storyboard and draft renders.
    2. **Editorial components:** `DocumentHighlight`, `PhotoStack`, `Lineup`, `ZoomLens`, `CountryMap`, explainers, schematics; one layout is never used twice in a row; every label gets its reading time.
    3. **Cutouts:** `rembg`/SAM2/RVM for depth and text behind a subject.
    4. **Easing library:** measured cubic-bezier curves (`easeOutExpo`, `easeOutQuint`, `easeOutCubic`, `easeInOutCubic`), never linear.
    5. **Quality gate:** contact sheet, motion strip and the ten-dimension art-director rubric.
- **LAYERED ANIMATION LAW (`.agents/skills/documentary-production/references/layered_motion_guide.md`; wins over any older text on blur, flatness or still holds):**
  1. **Real depth:** 3-6 Z-layers in one 3D camera space: living ground (six papers, 2-3 changes a second), set, subjects with shadows, **words and hand marks fixed to surfaces in the scene**, faster foreground, optical finish. The camera never stops.
  2. **12 on 24:** live film stays 24 fps. Graphics, cutouts, reveals and marks are posed at **12 fps** (15 in a 30 fps film) with **no motion blur on graphics or text** (a short blur is allowed only across a tracking transition). Elements arrive one at a time on spoken words, land with one small overshoot, and reveal with uneven torn or inked edges.
  3. **Materials, not styles:** name physical materials and lock muted neutrals plus ONE accent per film or chapter. Pick a look: `1 Black & White Archival`, `2 Colour Collage`, `3 Colour Print / Editorial`, `4 Paper-Cut Diorama`, `5 Full 3D Camera Scenes`.
  4. **Type is set in code,** never by an image model. Scene type comes from `assets/fonts/editorial/`; Cormorant Garamond Medium is for bottom subtitles only. Cutouts use `rembg`/SAM2 or flat `#00FF00`.
  5. **Transitions need a reason:** a 3D tracking move or torn-paper peel only when the argument, place or emotional chapter changes.
  6. **Build with** `.agents/skills/layered-motion-engine/engine/render_layered.py`: storyboard, 360p draft, side-by-side critique, then master. It writes the `.motion.json` the validator reads.
- **FULL CREATIVE ARSENAL TO DEPLOY LIBERALLY ACROSS EVERY FILM:**
  - **Tactile Archival Materiality:** Warm matte archival paper (`#ECE4D5`/`#D9CFBB`) or dark slate editorial desk (`#1A1714`) with `12fps` posterized paper/halftone grain, realistic multi-pass contact & drop shadows, and soft vignette.
  - **2.5D Multi-Photo Collages, Photo Walls, Film Strips & Cutouts:** Staggered gliding photo boards (`40–85ms` staggers), film-strip montages, and `rembg`/SAM2/RVM foreground cutouts floating in Z-depth with parallax, **text-behind-subject reveals**, posed at 12 fps with no blur.
  - **Animated Documents, Emails, Receipts, Messages, Articles & UI Breakdowns:** Cubic-bezier 2.5D camera drift, `mix-blend-mode: multiply` warm amber highlighter sweeps, hand-drawn terracotta underlines, detail loupes, and synchronized paper/marker/shutter micro-SFX (`±1 frame`).
  - **Global Natural Earth Maps, Historical Explainers, Timelines, Split-Screens, Data/System Diagrams & Visual Metaphors:** Real vector coastlines from `assets/maps/` (`ne_110m_countries.geojson` / `world_countries_110m.topojson`), eased quadratic travel routes & map zoom-ins, **dedicated historical explainer animations whenever narration unpacks place history** (`HistoricalTimeline` era scrubs, `HistoricalMapEvolution` showing shifting borders/trade routes/reclamation/urban growth, `ArchivalDocumentReveal` broadsheets/treaties/blueprints with multiply highlighter sweeps, `PastVsPresentSplit` then-vs.-now contrasts, `UrbanSystemExplainer` architectural/policy/economic schematics, and `CutoutHistoricalStaging` 2.5D archival parallax), bespoke editorial chapter openers, and tactile match-cut graphic bridges.
  - **History-to-Visual Rule (Zero Wallpaper B-Roll Over History):** Whenever the narration explains a place's history, urban design, policy, or cultural origin (Rule 2 Layer 1), NEVER leave generic B-roll wallpaper underneath — build a purpose-designed, fact-locked editorial documentary historical explainer animation (every year, number, boundary, and label verified against `film_XX/scripts/production_blueprint.md`).
- **STRICT CONFLICT FILTER — BANNED AI SLOP & TIKTOK SPILLOVER (Programmatically Blocked):**
  - Ugly static corner location/date stamps (`location_stamp`), generic boxy callout rectangles/pills (`callout_text`), cheap template chapter cards (`chapter_card`).
  - **Crude FFmpeg `zoompan=`** or stiff linear PIL resize for photo/document sequences.
  - **TikTok/Reels word-by-word karaoke captions**, bold ALL-CAPS neon sans-serif popups, emoji spam, cartoon stickers, loud gaming-style graphics, comic thick borders.
  - Robotic repetitive `1.07x` zoom spam (`slow_push_in`), manic `1.15x–1.25x` talking-head punch-in zoom spam, cheesy template-app glitch/spin/light-leak transitions.
  - Lazy bare editing (gluing raw clips end-to-end with 0–2 token graphics or muted raw audio).
- **EDITORIAL ART DIRECTION, FRAME-BY-FRAME REFERENCE FIDELITY & ANTI-AI SIMPLICITY LAW (`.agents/skills/editorial-art-direction/SKILL.md` + `explainer_graphics_reference.md`):**
  - **Mandatory Pre-Animation Frame-by-Frame Editorial Study:** NEVER improvise generic AI layouts. Before coding ANY animation, consult `.agents/skills/editorial-art-direction/references/explainer_graphics_reference.md` AND study the matching sequence in **`reference_videos/editorial_explainers/`** frame-by-frame to strictly match hand-made editorial artwork choices (depending on what the narration is saying), typography placement, color grounds, and kinetic physics (`280–380ms` invisible baseline mask reveals `easeOutExpo`, hard rhythmic headline cuts with `1.00→1.02` micro-creep, `2px` white map spotlight rings + outer dim + `0.33s` snap-magnify, crisp `#F7F7F5`/`#E6E6E2`/`#555B60` data grounds on living paper, short soft contact shadows between real layers, and `1px–2px` architectural lines).
  - **Immersive Opening Titles Directly Over Live Film:** Open directly inside a breathtaking real filmed clip and drop a **simple, bold, big editorial title right on top of the live clip** (or cleanly masked behind a moving subject) — **NO fake background cards, NO boxed title layouts, NO fake dark tilted desks, NO dot-grid/corner-bracket AI clutter**.
  - **Narration-to-Clip Visual Justice:** Every spoken line MUST be visually earned and elevated by the exact right filmed clip (emotional weight, light, movement, human presence) — never lazy placeholder B-roll.
  - **Zero Childish / Generic / AI-Generated-Looking Animations:** Ban crude hand-coded SVG cartoons/clipart, generic system/browser fallback fonts, fake tilted dark-desk templates, muddy rainbow palettes, and over-decorated boxes. ALWAYS load verified editorial typefaces from **`assets/fonts/editorial/`** (`Instrument Serif`, `Playfair Display`, `Libre Franklin`, `DM Sans`, `IBM Plex Mono`) + **`assets/fonts/`**, lock **ONE disciplined editorial palette + ONE signature accent color per film**, preserve `40%–70%+` clean negative space, and prefer **razor-sharp hand-made editorial simplicity over real footage/photography** over forced synthetic graphics.
- **MANDATORY ART-DIRECTOR QA GATE:** Every rendered motion sequence MUST be inspected via `8fps` contact sheet + `10fps` motion strip (`.agents/skills/layered-motion-engine/scripts/motion_qa_sheet.py`), pass the **Blunt "Would This Air on Broadcast?" Anti-AI Kill Switch**, and score **`≥ 8/10` on ALL 10 dimensions** of our Art-Director Review Rubric before entering any timeline.

---

## RULE 5: Raw Voiceover Cleanup & Mandatory Post-Assembly Re-Transcription Verification
- Run high-accuracy word-level transcription (`faster-whisper` large-v3 / `whisperx` with `condition_on_previous_text=False`, `vad_filter=False`) and align to `film_XX/scripts/narration_script.md` line by line.
- Ruthlessly delete **every** stumble, misread, false start, stutter, repeated phrase, and weaker earlier retake; keep **ONLY the single cleanest, best-delivered take** per sentence.
- Remove clicks, plosives, and mouth noise; bridge splices with **`25ms–60ms` cosine micro-crossfades** and extracted **clean room tone** while preserving natural human breaths and late-night pacing.
- **MANDATORY POST-ASSEMBLY RE-TRANSCRIPTION (ZERO RETAKES GUARANTEED):**
  - Export standalone `film_XX/audio/vo_master.wav`, then **re-transcribe `vo_master.wav` itself** into `film_XX/project/timelines/vo_master_transcript.json`.
  - Programmatically verify: **`repeated_sentence_count == 0`**, **`false_start_count == 0`**, and **`duplicate_4gram_count == 0`** (back-to-back or within 15 seconds, excluding script-intentional refrains).
  - Save **`film_XX/project/qc/vo_cleanup_audit.md`** listing every deleted retake/mistake with its original raw timestamp.

---

## RULE 6: Strict Caption Lock & Verified cinema Serif Font (Zero Fallbacks)
- **EXACT TEXT ONLY:** Never invent, paraphrase, summarize, or auto-rewrite captions. Subtitles MUST match `film_XX/scripts/narration_script.md` **word-for-word** (including exact spelling & capitalization of all proper nouns).
- **VERIFIED FONT FILE REQUIRED:** Static cinema serif `.ttf` files (`Cormorant Garamond Medium/SemiBold`, `EB Garamond Medium`, `Libre Baskerville Regular`) live in **`assets/fonts/`** (and are copied into `film_XX/project/fonts/` by `scripts/new_film.py`). Verify anytime via `python3 tools/ensure_cinema_fonts.py --verify`.
- **HARD FAIL ON FALLBACK:** Every render pipeline MUST explicitly load the verified serif font directory via `fontsdir=`. Silent fallback to Arial, DejaVu Sans, Roboto, Helvetica, or any sans-serif font is a **critical build failure**.
- **MANDATORY SUBTITLE STYLING:**
  - **Color:** Warm cinema off-white `#F3EFE6` (`&H00E6EFF3` in ASS)
  - **Case:** Sentence case (**NEVER** all-caps)
  - **Scale:** Theatrical size (`~3.6%–4.0%` frame height, e.g., `39px–43px` at `1080p`), subtle letter-spacing (`+0.02em`), bottom safe zone (`8%–10%` from bottom), max 2 balanced lines
  - **Clean Frame:** ZERO background boxes (`BorderStyle=1`), ZERO thick outlines (`Outline=0`), ZERO karaoke highlighting, ZERO bounce animations — **soft diffused drop shadow (`rgba(0,0,0,0.65)`) ONLY**
  - **Non-VO Silence:** ZERO subtitles during Mode A Verité, Mode B Musical, `[CINEMA HOLD]`, black breath, or live-dialogue segments.

---

## RULE 7: Canonical Color Pipeline (`assets/color/`), Anti-Boring 3-Mode Pacing & Silky Film-Grade Audio
1. **CANONICAL COLOR GRADING PIPELINE (ZERO GUESSING / ZERO COMPARISON / ZERO GENERATED LUTS):**
   - Canonical production assets in **`assets/color/`** (managed via `.agents/skills/color-grading/SKILL.md`):
     - Script: **`assets/color/film_print_grade.py`** (`build_film_print_grade(input_label, output_label, lut_path)`)
     - Primary 3D LUT: **`assets/color/warm_negative_film.cube`**
     - Companion Film-Print LUT: **`assets/color/print_film_emulation.cube`**
     - DaVinci Resolve Node Tree Reference: **`assets/color/warm_film_node_tree.md`**
   - **DIRECT EXECUTION ONLY:** Directly import and execute `assets/color/film_print_grade.py` (`build_film_print_grade`) with `assets/color/warm_negative_film.cube` for ALL future films .
   - **STRICTLY BANNED:** Do NOT run image-to-image color comparison against inspiration videos, do NOT generate custom LUTs, and do NOT stack competing creative FFmpeg `eq`/`colorbalance`/`curves` filters on top of `build_film_print_grade`.
   - **Minimal Technical Pre-Prep ONLY:** Tone-map HDR (Dolby Vision / HLG / PQ) cleanly to Rec.709, and apply gentle pre-exposure / white-balance correction *only* on severely blown-out or underexposed raw clips *before* feeding balanced Rec.709 input into `build_film_print_grade`.
   - Export **`film_XX/project/qc/qc_color_proof.jpg`** showing 6 core scenes (Raw Rec.709 vs. Final `build_film_print_grade` look).
2. **ANTI-BORING 3-MODE ARCHITECTURE & DYNAMIC PACING CONTRAST:**
   - Alternate intentionally across **3 Documentary Modes** targeting **`~35%–48%`** living/breathing non-VO space:
     - **Mode A — Verité "Living Place" & Substantial Live In-Camera Talk (`mode: "mode_a_verite"`):** Zero studio VO, music stripped to silence/bare air (or whisper-soft under live speech), bringing real clip nat sound AND **curated, substantial live on-camera talking moments** (`"has_dialogue": true` / `"live_talk": true`) forward over a seamless continuous ambient bed. Never mute or talk over substantial live speech!
     - **Mode B — Cinematic Musical Sequences (`mode: "mode_b_musical"`):** Zero VO, emotionally dynamic multi-movement indie-documentary score (building, dropping to silence before key lines, swelling on payoffs — never flat looped elevator music) + layered crisp ambient texture.
     - **Mode C — Intimate Reflective VO + All-Out Editorial Motion Graphics (`mode: "mode_c_vo"`):** Personal late-night narration paired with bespoke editorial motion sequences and visual-verbal lock.
   - **Dynamic Pacing Contrast (NEVER Monotonous Uniform Shot Lengths):**
     - Hooks, energy, travel hustle, transit, curiosity, and editorial motion explainers → kinetic **`0.8s–2.2s`** rhythmic cuts driven by motion, match-cuts, and music beats.
     - Deep personal realizations, atmosphere, and emotional turns → earned **`4.5s–7.5s`** unhurried holds.
   - Tight, magnetic, zero-fat runtime: every single minute must earn viewer retention.
3. **SILKY FILM-GRADE AUDIO MIXING & BROADCAST MASTERING:**
   - **Per-Clip Nat-Sound Cleanup:** `80–100 Hz` high-pass filter + gentle spectral denoise (`afftdn`, clean without metallic artifacts) on raw camera mic audio before mixing.
   - **Continuous Scene Ambience Beds:** Layer a seamless continuous ambient room-tone bed spanning the full duration of every scene so background sound NEVER cuts or drops out on shot changes.
   - **Constant-Power Crossfades & J/L-Cuts:** Smooth **`300ms–750ms`** constant-power crossfades (`qsin`/`tri`) + **`0.5s–1.8s`** J/L-cuts across EVERY clip boundary (**zero 0ms hard cuts**).
   - **NO FLAT BACKGROUND MUSIC (`references/dynamic_music_architecture.md`):** Write an energy arc, then score in movements: `curious`, `kinetic`, `intimate`, `payoff`, and chosen `silence`. Every cue change is a written bridge (drop to silence `0.8-2.5s`, hit, reverse swell, ambient cover, or same-key overlap), never one track fading out while another fades in. Under narration words lead the cut; lock cuts to beats in sequences with no voice.
   - **Instrumental law:** ZERO singing, humming, choir or voice-like pads under narration, confirmed by listening.
   - **Tactile micro-SFX:** every graphic movement and transition gets quiet, real-feeling foley within one frame. Build music and effects stems with `tools/build_score.py`.
   - **Broadcast Master Spec:** Two-pass `loudnorm` (`I=-14.0 LUFS`, `TP=-1.8`, `LRA=11`) guaranteeing final AAC master lands at **`-14.0 LUFS (±1.0)`** integrated and **`<= -1.0 dBTP`** true peak, with zero clipping and zero seam clicks.

---

## RULE 8: Mandatory Pre-Render Approval Gate (Enforced by Code)
Before ANY full final video render, agents MUST pass `tools/validate_film_build.py`:
```bash
python3 tools/validate_film_build.py --film-dir film_XX \
  --script film_XX/scripts/narration_script.md \
  --subtitles film_XX/subtitles/<locked>.ass \
  --audio <mixed_master.wav_or_mp4> \
  --vo-master film_XX/audio/vo_master.wav \
  --vo-transcript film_XX/project/timelines/vo_master_transcript.json \
  --render-script film_XX/project/scripts/<renderer>.py \
  --require-previews
```
The validator programmatically **BLOCKS** rendering on any violation of Rules 1–10 (script deliverables, canonical `assets/color/` pipeline, zero clip recycling, Rule 10 location alignment, all-out editorial motion-graphic density & anti-zoompan, dynamic ASL pacing contrast, 3-Mode breathing + non-muted nat sound, re-transcribed `vo_master.wav` zero-retake proof, audio seam continuity, verified static serif font + 100% locked caption diff, `-14.0 LUFS` / `-1.0 dBTP` loudness, layered motion craft, measured music variety, and synced micro-SFX). The last three block new films and can be relaxed for one run with `--craft legacy`.

**Mandatory Pre-Export User Sign-Off Package:** Before exporting ANY full final video, STOP and present:
1. `tools/validate_film_build.py` **PASS report** + **`clip_usage_audit.json`** summary.
2. **`vo_cleanup_audit.md`** + standalone **`film_XX/audio/vo_master.wav`** proving `0` retakes/repeated sentences.
3. **`qc_color_proof.jpg`** (6 core scenes graded directly via `assets/color/film_print_grade.py` + `assets/color/warm_negative_film.cube`) + a **30–45s rendered preview reel** combining layered editorial motion sequences, a kinetic rhythmic montage with silky crossfaded audio + continuous ambient bed, and a cleaned VO-to-Verité transition with verified Cormorant Garamond serif subtitles.

---

## RULE 9: Safe Git & GitHub Workflow
- Maintain `.gitignore` enforcing 100MB-safe media exclusions (no raw videos, renders, WAV/MP3/FLAC, heavy vendor caches, or `.venv`) while tracking all skills, scripts, `assets/fonts/`, `assets/color/`, `assets/maps/`, `assets/textures/`, `docs/`, blueprints, locked subtitles, timelines, `clip_usage_audit.json`, validator tools, and `.gitkeep` anchors.
- After completing any major milestone on a film or system upgrade, stage tracked changes and commit with a clean conventional message (`feat(film_XX): ...`, `refactor(system): ...`, or `chore(skills): ...`). Push only when the project owner asks.

---

## RULE 10: Strict Location & Visual Context Alignment (Zero Mismatched Clips)
- **Whatever exact location, setting, or subject is being narrated MUST match what is actually visible on screen.** NEVER drop random/mismatched clips just to fill gaps.
- **Dual Verification Mandatory Before Timeline Placement:**
  1. Check chronological metadata / timestamps / GPS order from `gphotos_index.json` / `footage_manifest.json`.
  2. Visually inspect keyframes / contact sheets — **never guess from filenames**.
- **Explicit Tagging:** Every non-black, non-synthetic filmed shot in `final_edit_plan.json` MUST carry `"location_tag"` (what the clip actually shows), `"expected_location"` (what the narration beat calls for), and `"visual_verified": true`. `tools/validate_film_build.py` programmatically **BLOCKS** any mismatch or unverified shot.

---

## Unified Modular Skill Architecture (`.agents/skills/`)
Zero duplicate or conflicting triggers — one master orchestrator delegating cleanly to specialist sub-skills:
- **Master Orchestrator:** `.agents/skills/documentary-production/SKILL.md` — Owns all 10 Rules and end-to-end production orchestration (with modular references for auto-scriptwriting, editorial craft, audio/VO engineering, and pre-render QA).
- **Specialist Sub-Skills:**
  - `.agents/skills/documentary-scriptwriting/SKILL.md` — Step 1 Automatic High-Production Documentary Scriptwriting (`narration_script.md` + `production_blueprint.md`).
  - `.agents/skills/editorial-art-direction/SKILL.md` — Senior Editorial Art Direction, Immersive Live-Clip Opening Titles, Narration-to-Clip Visual Justice, Editorial Typography (`assets/fonts/editorial/`) & Anti-AI / Anti-Childish Simplicity Kill Switch.
  - `.agents/skills/layered-motion-engine/SKILL.md` — Layered 3D / 12 fps Editorial Motion Engine (stack), Conflict Filter & Art-Director QA (`docs/motion_capability_matrix.md`).
  - `.agents/skills/color-grading/SKILL.md` — Canonical Color Grading Pipeline (`assets/color/film_print_grade.py` + `warm_negative_film.cube` + `qc_color_proof.jpg`).
  - `.agents/skills/footage-editing/SKILL.md` — Raw footage indexing (`gphotos_culler.py`, `inspect_footage.py`), timeline assembly & `render_docu.py` utilities.
  - `.agents/skills/youtube-launch-kit/SKILL.md` — Post-approval YouTube launch kit (titles, description with exact chapters & verified music credits, SEO tags/hashtags, editorial 1280×720 thumbnails + Two-Scale QC, 3 cross-platform 9:16 teasers + 1 dedicated YouTube Shorts bridge cut, and TikTok/IG/YT captions).
  - `.agents/skills/new-film/SKILL.md` — Thin `/new-film` slash-command entry wrapper routing immediately to `documentary-production`.
