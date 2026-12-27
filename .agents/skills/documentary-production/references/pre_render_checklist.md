# Mandatory Pre-Render Validation & User Sign-Off Checklist (Rule 8)

No full final video render may begin until **EVERY** check below passes programmatically in `tools/validate_film_build.py` and the User Sign-Off Package is approved.

---

## Step 1 — Run the Programmatic Validation Gate

```bash
python3 tools/validate_film_build.py \
  --film-dir film_XX \
  --plan film_XX/project/timelines/final_edit_plan.json \
  --script film_XX/scripts/narration_script.md \
  --subtitles film_XX/subtitles/captions.ass \
  --audio film_XX/exports/preview_reel.mp4 \
  --vo-master film_XX/audio/vo_master.wav \
  --vo-transcript film_XX/project/timelines/vo_master_transcript.json \
  --render-script film_XX/project/scripts/<renderer>.py \
  --require-previews \
  --json-report film_XX/project/qc/validation_report.json
```

### All 15 Programmatic Checks Enforced in Code (Hard-Fail on Violation)
1. **Isolated Scaffolding, Auto-Script Deliverables & Research Dossier:** Verifies `film_XX/` standard tree + BOTH `scripts/narration_script.md` AND `scripts/production_blueprint.md` exist with substantive content including a **Place Research / Historical Context & Authenticity** section (plus `cinema_grammar_blueprint.md` when `--require-blueprint` is set).
2. **Zero Clip Recycling & Ruthless Curation:** `duplicate_count == 0` (max `1` explicitly tagged `CALLBACK` between Cold Open & Outro), zero utilization quota trap, writes `project/timelines/clip_usage_audit.json`.
3. **Rule 10 Strict Location & Visual Context Alignment:** 100% of non-black, non-motion filmed shots carry `"location_tag" == "expected_location"` and `"visual_verified": true`.
4. **All-Out Editorial Motion-Graphics Density, Historical Explainers & Variety:** Requires real compositor-rendered motion assets from the motion stack woven across the film (rejects bare 0–2 token graphic timelines), requires at least 1 dedicated historical/context explainer animation (`HistoricalTimeline`, `HistoricalMapEvolution`, `ArchivalDocumentReveal`, `PastVsPresentSplit`, `UrbanSystemExplainer`, or `CutoutHistoricalStaging`) on full documentaries (`>= 3 min`), and flags back-to-back identical templates.
5. **Anti-AI-Slop, Anti-Zoompan & Conflict Filter:** Blocks `location_stamp`, `callout_text`, `chapter_card`, `slow_push_in`, TikTok/karaoke/emoji/loud gaming-style slop tokens, crude FFmpeg `zoompan=`, and global raw-audio muting.
6. **Dynamic ASL Pacing Contrast:** Verifies shot duration spread includes BOTH kinetic cuts (`<= 2.4s`) AND earned holds (`>= 4.2s`) with healthy variance (`stdev >= 0.9s`) — blocks monotonous flat pacing.
7. **3-Mode Documentary Breathing Ratio:** Verifies `mode_a_verite`, `mode_b_musical`, and `mode_c_vo` are all active with `~35%–48%` target breathing space (blocks wall-to-wall `> 68%` VO).
8. **Canonical Color Pipeline (`assets/color/`):** Verifies `assets/color/film_print_grade.py`, `warm_negative_film.cube`, and `warm_film_node_tree.md` exist, render script directly invokes `build_film_print_grade` + `.cube`, and blocks legacy `reference_matched.cube` or LUT generation.
9. **Post-Assembly VO Re-Transcription Proof:** Re-transcribed `vo_master.wav` (`vo_master_transcript.json`) proves `repeated_sentence_count == 0`, `false_start_count == 0`, `duplicate_4gram_count == 0`, and `project/qc/vo_cleanup_audit.md` exists.
10. **Verified Static cinema Serif Font & Styling (Zero Fallbacks):** Verifies static `.ttf` (`Cormorant Garamond` / `EB Garamond` / `Libre Baskerville`) loaded via `fontsdir=`, `#F3EFE6`, sentence case, `3.6%–4.0%` scale, bottom safe zone `8%–10%`, soft shadow ONLY, zero boxes/strokes/karaoke, zero overlap with silent holds.
11. **100% Strict Caption Lock:** Word-for-word sequence diff between `.ass`/`.srt` and `scripts/narration_script.md` (`0` mismatches, exact proper-noun capitalization).
12. **Broadcast Audio Loudness & Audio Seam Continuity:** `-14.0 LUFS ± 1.0`, `<= -1.0 dBTP`, AND `0` sample clicks / abrupt noise-floor jumps across cut boundaries.
13. **Layered Motion Craft (`MOTION_CRAFT`):** Every graphic has a `.motion.json` from the engine showing real depth, 12 fps poses (15 at 30 fps), no blur, a living camera, staggered entrances and reasons for transitions; no `zoompan` in any project script.
14. **Dynamic Music Variety (`MUSIC_VARIETY`):** `music_cues.json` with moods and bridges, and `audio/stems/music.wav` measured for movements, level range and drops. One flat loop fails.
15. **Tactile Micro-SFX (`MICRO_SFX`):** `audio/stems/sfx.wav` has an audible effect within one frame of every graphic movement.

Checks 13-15 block new films (relax for one run with `--craft legacy`). Self-test: `python3 tools/test_craft_checks.py`.

---

## Step 2 — Mandatory Pre-Export User Sign-Off Package

Before rendering ANY full master, STOP and present:
1. **Validator PASS Report** (`tools/validate_film_build.py` output + `clip_usage_audit.json` summary).
2. **VO Cleanup Proof:** `film_XX/project/qc/vo_cleanup_audit.md` + standalone `film_XX/audio/vo_master.wav` (`0` retakes/repeats).
3. **6-Scene Color Proof Sheet (`film_XX/project/qc/qc_color_proof.jpg`):** 6 core scenes graded directly via `assets/color/film_print_grade.py` + `assets/color/warm_negative_film.cube`.
4. **Motion QA Contact Sheets & Motion Strips (`film_XX/project/qc/`):** Proving every rendered editorial motion sequence passed `≥ 8/10` on our 10-Dimension Art-Director Rubric.
5. **30–45s Rendered Preview Reel (`film_XX/exports/preview_reel.mp4`):** Showcasing layered editorial motion sequences, a kinetic rhythmic montage (`0.8s–2.2s`) with silky constant-power crossfaded audio + continuous scene ambient bed, and a cleaned VO-to-Verité transition with canonical color & verified `Cormorant Garamond` serif subtitles.

---

## Step 3 — Post-Render Final Verification & GitHub Delivery

1. After user sign-off, export full clean + subtitled masters into `film_XX/exports/`.
2. Re-run `tools/validate_film_build.py --film-dir film_XX --audio film_XX/exports/<final_subtitled>.mp4` to confirm final muxed audio meets `-14.0 LUFS ± 1.0`, `<= -1.0 dBTP`, and `0` seam discontinuities.
3. Commit tracked project artifacts (`feat(film_XX): ...`). Push only when the project owner asks.
