# Documentary Film Style Bible — The Aesthetic Compass

This style bible mirrors [`AGENTS.md`](../../../../AGENTS.md) and [`documentary-production/SKILL.md`](../../documentary-production/SKILL.md) as the unified creative compass across all future `film_XX/` projects. Every principle below is programmatically enforced in `tools/validate_film_build.py`.

---

## 1. The Four Creative Pillars

### A. Editorial Documentary — All-Out Editorial Motion Graphics & Curiosity Hooks
- **First-10-Seconds Cold Open Hook:** Drop the viewer straight into visual/auditory tension, contrast, or an irresistible curiosity gap. Never open with channel greetings or throat-clearing.
- **ALL-OUT High-Craft Motion Graphics (Layered Engine — Stop Holding Back):**
  - Actively deploy bespoke, code-rendered `1080p/24fps` editorial motion graphics across **EVERY ACT** via `.agents/skills/layered-motion-engine/SKILL.md`: archival matte paper/desk boards + `12fps` grain, 2.5D multi-photo collages & film strips, `rembg`/SAM2/RVM subject cutouts & text-behind-subject reveals, animated documents/emails/receipts/messages/UI with multiply highlighter sweeps, offline Natural Earth global maps (`assets/maps/`) & routes, timelines, comparison split-screens, editorial data/system diagrams, visual metaphors, bespoke chapter openers, tactile match-cut bridges, posed at 12 fps with no blur on graphics — every sequence passing our 10-Dimension Art-Director Rubric (`≥ 8/10`).
- **Dynamic Pacing Contrast:** Combine kinetic **`0.8s–2.2s`** match-cut montages and motion explainers with earned **`4.5s–7.5s`** unhurried emotional holds.

### B. Documentary Patience & Silky Living Sound (3-Mode Architecture)
- **3 Alternating Modes (~35%–48% Living Space):** Alternate **Mode A (`mode_a_verite` — foreground nat sound, bare/no music)**, **Mode B (`mode_b_musical` — dynamic multi-movement score + layered ambience)**, and **Mode C (`mode_c_vo` — intimate reflective VO + editorial motion graphics)**.
- **Silky Audio Continuity (Zero 0ms Hard Cuts):** Per-clip `80–100 Hz` HPF + gentle `afftdn`, continuous seamless scene ambience beds across every scene, mandatory **`300ms–750ms` constant-power crossfades** (`qsin`/`tri`) + **`0.5s–1.8s` J/L-cuts** across EVERY cut, tactile micro-SFX (`±1 frame`) on every graphic, and two-pass `-14.0 LUFS` (`TP=-1.8` intermediate → `<= -1.0 dBTP` final) broadcast mastering.

### C. Canonical Color Pipeline & Verified cinema Serif Subtitles
- **Canonical Color Pipeline (`assets/color/`):**
  - Directly execute **`assets/color/film_print_grade.py`** (`build_film_print_grade`) + **`assets/color/warm_negative_film.cube`** (companion `print_film_emulation.cube`, DaVinci reference `warm_film_node_tree.md`).
  - Minimal technical HDR→Rec.709 tone-mapping and gentle pre-exposure/WB rescue ONLY on severely flawed clips prior to `build_film_print_grade`. ZERO LUT generation, ZERO reference color comparison, ZERO competing creative color filters.
- **Verified Static cinema Serif Subtitles (Zero Fallbacks):**
  - Explicit static `.ttf` (`Cormorant Garamond Medium`, `EB Garamond Medium`, or `Libre Baskerville Regular` in `assets/fonts/` loaded via `fontsdir=`), `#F3EFE6`, sentence case, `3.6%–4.0%` scale, bottom safe zone `8%–10%`, soft diffused drop shadow ONLY, zero boxes/strokes/karaoke, absent during Mode A/B/silent holds, 100% word-for-word locked to `narration_script.md`.

### D. Personal 1 AM Retrospective Voice & Verified Zero-Retake VO Cleanup
- **Auto-Scripted Before Recording/Editing (Rule 2):** Every film starts with auto-drafted `narration_script.md` + `production_blueprint.md` fusing editorial journalistic structure with honest 1 AM personal reflection (zero "see-say", zero clichés).
- **Verified Zero-Retake VO Cleanup (Rule 5):** Word-level alignment (`faster-whisper` large-v3), ruthless retake deletion, `25ms–60ms` crossfades + clean room tone, and mandatory **post-assembly re-transcription of `vo_master.wav`** proving `repeated_sentence_count == 0`, `false_start_count == 0`, `duplicate_4gram_count == 0` + `vo_cleanup_audit.md`.

---

## 2. Hard Anti-Patterns (Programmatically Blocked in `tools/validate_film_build.py`)

1. **NO Clip Recycling & NO Quota Trap:** Every unique raw clip used AT MOST ONCE (max 1 tagged `CALLBACK`; `duplicate_count == 0`). Curate **best shots only** — never pad the film with mediocre clips to hit an arbitrary utilization %.
2. **NO AI-Slop Overlays, Crude `zoompan`, or TikTok Spillover:** Zero `location_stamp`, `callout_text`, template `chapter_card`, robotic `slow_push_in`, FFmpeg `zoompan=`, karaoke word-pop captions, neon loud gaming-style graphics, emoji pops, or template-app glitches.
3. **NO Location Mismatches (Rule 10):** 100% dual-verified `location_tag == expected_location` + `visual_verified: true`.
4. **NO Monotonous Flat Pacing or Lazy Bare Edits:** Must combine kinetic cuts (`<= 2.4s`) with earned holds (`>= 4.2s`) and weave rich, varied editorial motion graphics throughout the entire film.
