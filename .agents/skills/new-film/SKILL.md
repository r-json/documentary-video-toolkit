---
name: new-film
description: >-
  Thin /new-film slash-command entry router for Google Photos album links or raw footage
  folders. Trigger ONLY when the user explicitly runs `/new-film <album_or_folder>`.
  Immediately delegates all 10 production rules, auto-scripting, layered editorial motion
  graphics, canonical color grading, silky audio engineering, and validation
  to the master orchestrator skill `documentary-production`.
---

# `/new-film` — Entry Router to Master Orchestrator

When the user invokes `/new-film <TOPIC_OR_GOOGLE_PHOTOS_LINK_OR_FOLDER>`, immediately load and execute the **Master Orchestrator** ([`documentary-production/SKILL.md`](../documentary-production/SKILL.md)) and [`AGENTS.md`](../../../AGENTS.md) as the Single Source of Truth.

## Exact Delegation Sequence (Zero Duplicate Rules)
1. **Scaffold (Rule 1):** `python3 scripts/new_film.py [optional_short_slug]` (never overwrite an existing `film_XX/`).
2. **Optional Album Download:** If a Google Photos URL is supplied, run `.agents/skills/footage-editing/scripts/gphotos_culler.py` to scan contact sheets, visually pick winners, and download into `film_XX/raw_clips/`.
3. **Index Footage (Rules 3 & 10):** Run `.agents/skills/footage-editing/scripts/inspect_footage.py film_XX/raw_clips` and visually inspect keyframes.
4. **Auto-Script & Blueprint (Rule 2 — Mandatory Step 1):** Delegate to [`documentary-scriptwriting`](../documentary-scriptwriting/SKILL.md) to automatically draft BOTH `film_XX/scripts/narration_script.md` and `film_XX/scripts/production_blueprint.md` (plus `cinema_grammar_blueprint.md` if an inspiration video is supplied). Stop for user script lock / VO recording.
5. **All-Out Editorial Motion Graphics (Rule 4):** Delegate to [`layered-motion-engine`](../layered-motion-engine/SKILL.md) for all code-rendered `1080p/24fps` motion sequences + `≥ 8/10` Art-Director QA Gate.
6. **Canonical Color Grading (Rule 7):** Delegate to [`color-grading`](../color-grading/SKILL.md) (`assets/color/film_print_grade.py` + `assets/color/warm_negative_film.cube` + `qc_color_proof.jpg`).
7. **VO Cleanup, Silky Audio, Serif Subtitles & Pre-Render Gate (Rules 5–10):** Follow [`documentary-production/references/audio_vo_engineering.md`](../documentary-production/references/audio_vo_engineering.md) and [`pre_render_checklist.md`](../documentary-production/references/pre_render_checklist.md), pass `tools/validate_film_build.py`, present the User Sign-Off Sample Package. After sign-off, commit tracked artifacts and push only if asked.
