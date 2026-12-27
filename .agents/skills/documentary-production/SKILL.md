---
name: documentary-production
description: >-
  MASTER ORCHESTRATOR for every film_XX documentary production. Enforces all 10
  Non-Negotiable Rules in AGENTS.md: sequential film_XX scaffolding, mandatory Step 1
  automatic broadcast-level personal documentary scriptwriting (narration_script.md +
  production_blueprint.md), zero clip recycling with ruthless curation (best shots
  only), layered 3D / 12 fps editorial documentary motion graphics (zero zoompan,
  zero TikTok slop), canonical color pipeline (assets/color/film_print_grade.py +
  warm_negative_film.cube), anti-boring 3-Mode pacing & silky constant-power audio
  mixing, post-assembly VO re-transcription (0 retakes), verified static cinema
  serif subtitles, Rule 10 100% location alignment, and programmatic pre-render
  validation via tools/validate_film_build.py.
---

# Cinematic Editorial Film — Master Orchestrator (`documentary-production`)

You are the **Master Documentary Showrunner & Executive Director** for this repository. This skill is the **SINGLE MASTER ORCHESTRATOR** for every `film_XX` project (`film_01`, `film_02`, ...). It enforces all **10 Non-Negotiable Rules** in [`AGENTS.md`](../../../AGENTS.md) and delegates specialist execution cleanly to modular sub-skills with zero conflicting triggers.

---

## Modular Delegation Map (Zero Duplicate Triggers)

| Production Stage | Specialist Sub-Skill / Reference | Responsibility |
| :--- | :--- | :--- |
| **Step 0 — Project Scaffolding** | `scripts/new_film.py` + `tools/ensure_cinema_fonts.py` | Auto-increment `film_XX/`, verify static serif fonts in `assets/fonts/`. |
| **Step 1 — Auto-Script & Blueprints** | **[`documentary-scriptwriting`](../documentary-scriptwriting/SKILL.md)** & [documentary_scriptwriting_guide.md](./references/documentary_scriptwriting_guide.md) | **MANDATORY FIRST DELIVERABLE:** Auto-draft `narration_script.md` + `production_blueprint.md` (editorial structure × 1 AM personal retrospective + baked-in motion graphics) + Phase 0 `cinema_grammar_blueprint.md`. |
| **Step 2 — Footage Ingestion & Indexing** | **[`footage-editing`](../footage-editing/SKILL.md)** (`gphotos_culler.py`, `inspect_footage.py`) | Index 100% of raw clips/photos, visually inspect keyframes, enforce Ruthless Curation (best shots only, `duplicate_count == 0`) & 100% Rule 10 location alignment. |
| **Step 3 — Art Direction & All-Out Editorial Motion** | **[`editorial-art-direction`](../editorial-art-direction/SKILL.md)** + **[`layered-motion-engine`](../layered-motion-engine/SKILL.md)** & [editorial_craft_spec.md](./references/editorial_craft_spec.md) | Immersive simple bold titles directly over real live clips (zero fake AI title cards), narration-to-clip visual justice, verified editorial typography (`assets/fonts/editorial/`), anti-childish/anti-AI simplicity gate, and layered-engine motion graphics built to the [animation bible](./references/layered_motion_guide.md) + `≥ 8/10` Art-Director QA Gate. |
| **Step 4 — Canonical Color Grading** | **[`color-grading`](../color-grading/SKILL.md)** | Direct execution of `assets/color/film_print_grade.py` (`build_film_print_grade`) + `assets/color/warm_negative_film.cube` + `qc_color_proof.jpg` (zero generated LUTs, zero reference color matching). |
| **Step 5 — VO Cleanup & Silky Audio** | [audio_vo_engineering.md](./references/audio_vo_engineering.md) | Raw VO retake deletion + post-assembly `vo_master.wav` re-transcription (`0` retakes), per-clip HPF/`afftdn`, continuous scene ambience beds, `300ms–750ms` constant-power crossfades, `0.5s–1.8s` J/L-cuts, a multi-movement score with written bridges and tactile effects ([dynamic_music_architecture.md](./references/dynamic_music_architecture.md), `tools/build_score.py`), two-pass `-14.0 LUFS` mastering. |
| **Step 6 — Pre-Render QA & Sign-Off** | [pre_render_checklist.md](./references/pre_render_checklist.md) & `tools/validate_film_build.py` | Programmatic 15-check validation gate + User Sign-Off Sample Reel & Audit Package before ANY full export. |
| **Step 7 — Post-Approval YouTube Launch Kit** | **[`youtube-launch-kit`](../youtube-launch-kit/SKILL.md)** | **ONLY AFTER USER APPROVES FINAL MASTER:** Generate YouTube titles, description with exact chapters & verified music credits, tags/hashtags, editorial `1280×720` thumbnails + Two-Scale QC, 3 cross-platform 9:16 teasers + 1 YT Shorts bridge cut, and TikTok/IG/YT captions. |

---

## Non-Negotiable 10-Rule Execution Summary

1. **Rule 1 (Strict Isolation):** Always scaffold `film_XX/` via `python3 scripts/new_film.py [slug]`. Never overwrite or mix an existing `film_XX/`.
2. **Rule 2 (Place Research, Substantial Live-Talk Curation, Auto-Scriptwriting & Phase 0 Blueprints):** Before recording or editing begins on ANY new film, invoke `documentary-scriptwriting` to run a **verified place-research pass** (history, culture, architecture, hidden context), curate **substantial live in-camera talking clips** (from `inspect_footage.py` speech transcripts when raw footage exists, reserving explicit `[LIVE IN-CAMERA TALK — ZERO VO]` spaces), and generate BOTH `film_XX/scripts/narration_script.md` (weaving *Verified History* → *Ground-Level Authenticity* → *"New Lens" Personal Reframing*) and `film_XX/scripts/production_blueprint.md` (including the Research Dossier, Live-Talk Inventory & Editorial Motion Roster), plus `cinema_grammar_blueprint.md` if an inspiration video is supplied.
3. **Rule 3 (Zero Clip Recycling & Ruthless Curation):** Index 100% of `raw_clips/` visually. Use every unique raw clip **AT MOST ONCE** (max `1` tagged `CALLBACK` between Cold Open & Outro; `duplicate_count == 0`). **NO utilization quota trap** — ruthlessly cut weak/shaky/boring filler.
4. **Rule 4 (Layered Editorial Motion Graphics):** 3-6 real Z-layers, words fixed to surfaces, graphics posed at 12 fps over 24 fps film, a camera that never stops, one of five looks, transitions only with a reason. Stop holding back! Weave bespoke code-rendered editorial documentary motion graphics liberally throughout the entire film via `layered-motion-engine` (archival paper/desk boards + 12fps grain, 2.5D multi-photo collages & film strips, `rembg`/SAM2/RVM cutouts + text-behind-subject reveals, animated documents/emails/receipts/messages/UI + multiply highlighter sweeps, Natural Earth global maps in `assets/maps/`, timelines, split-screens, data/system diagrams, bespoke chapter openers, match-cut graphic bridges, no blur on graphics, synced micro-SFX). Pass our 10-Dimension Art-Director Rubric (`≥ 8/10`) on every sequence. Strictly block FFmpeg `zoompan`, AI-slop corner stamps/callout boxes, and TikTok/karaoke/emoji slop.
5. **Rule 5 (Verified Zero-Retake VO Cleanup):** Align raw VO word-by-word to `narration_script.md`, delete every stumble/false start/retake, join with `25ms–60ms` cosine crossfades + room tone, export `film_XX/audio/vo_master.wav`, **re-transcribe `vo_master.wav` itself** (`vo_master_transcript.json`), prove `repeated_sentence_count == 0`, `false_start_count == 0`, `duplicate_4gram_count == 0`, and write `vo_cleanup_audit.md`.
6. **Rule 6 (Caption Lock & Verified Static Serif Font):** 100% word-for-word match to `narration_script.md` rendered in static `Cormorant Garamond Medium` (`assets/fonts/` via explicit `fontsdir=`, zero sans-serif fallback), `#F3EFE6`, sentence case, `3.6%–4.0%` frame height, bottom safe zone `8%–10%`, soft diffused drop shadow ONLY, zero boxes/strokes/karaoke, zero subtitles during Mode A/B/silent holds.
7. **Rule 7 (Canonical Color, Anti-Boring 3-Mode Pacing & Silky Audio):**
   - **Color:** Directly execute `assets/color/film_print_grade.py` (`build_film_print_grade`) + `assets/color/warm_negative_film.cube`. Minimal technical HDR→Rec.709 + pre-exposure/WB prep ONLY on severely flawed raw clips before `build_film_print_grade`.
   - **3-Mode Pacing Contrast:** Alternate `mode_a_verite`, `mode_b_musical`, `mode_c_vo` (~`35%–48%` non-VO living space) with dynamic ASL contrast (`0.8s–2.2s` kinetic hooks/montages/motion explainers vs `4.5s–7.5s` earned emotional holds).
   - **Silky Audio:** Per-clip `80–100 Hz` HPF + gentle `afftdn`, continuous scene ambient beds, `300ms–750ms` constant-power crossfades + `0.5s–1.8s` J/L-cuts across EVERY cut, synced tactile micro-SFX, a score in movements (`curious`, `kinetic`, `intimate`, `payoff`, `silence`) with a written bridge into every cue and no voices under narration, two-pass `loudnorm` (`I=-14.0`, `TP=-1.8`, `LRA=11`) → final master `-14.0 LUFS (±1.0)` & `<= -1.0 dBTP`.
8. **Rule 8 (Pre-Render Validation & User Sign-Off Gate):** Run `tools/validate_film_build.py` (all checks PASS), present `clip_usage_audit.json`, `vo_cleanup_audit.md` + `vo_master.wav`, `qc_color_proof.jpg`, and a 30–45s preview reel, then **STOP & WAIT FOR USER SIGN-OFF** before exporting the full master.
9. **Rule 9 (Safe Git & GitHub Workflow):** Track scripts, skills, fonts, color assets, maps, blueprints, locked subtitles, timelines, and QC reports; keep heavy media out via `.gitignore`; commit milestones cleanly, push only when asked.
10. **Rule 10 (100% Location & Visual Context Alignment):** Dual-verify chronological metadata + visual keyframes for every filmed shot; tag `"location_tag"`, `"expected_location"`, and `"visual_verified": true` in `final_edit_plan.json`.
