---
name: footage-editing
description: >-
  Specialist footage-ingestion, visual-indexing, and timeline-assembly utility
  sub-skill orchestrated by documentary-production. Use specifically for running
  gphotos_culler.py (Google Photos album contact-sheet culling), inspect_footage.py
  (100% raw media indexing & keyframe extraction), and render_docu.py timeline
  assembly helpers. All creative, scripting, motion-graphics, color, audio, and
  validation policies are governed by AGENTS.md and documentary-production.
---

# Documentary Footage & Assembly Tooling (`footage-editing`)

Specialist **footage ingestion, visual indexing, and assembly helper** sub-skill orchestrated by [`documentary-production`](../documentary-production/SKILL.md).

**Single Source of Truth:** All 10 production rules live in [`AGENTS.md`](../../../AGENTS.md) and [`documentary-production/SKILL.md`](../documentary-production/SKILL.md). Never override them with legacy defaults.

---

## Available Utility Scripts

### 1. Google Photos Album Culler (`scripts/gphotos_culler.py`)
Scan an album into contact sheets before downloading only visually strong winners into `film_XX/raw_clips/` (Rule 3 — Ruthless Curation):
```bash
.venv/bin/python .agents/skills/footage-editing/scripts/gphotos_culler.py --scan "<ALBUM_URL>"
.venv/bin/python .agents/skills/footage-editing/scripts/gphotos_culler.py \
  --download-selected film_XX/project/timelines/selected_ids.json \
  --output film_XX/raw_clips --min-free-gb 3.0
```

### 2. 100% Raw Media Indexer & Keyframe Extractor (`scripts/inspect_footage.py`)
Index every raw clip and photo in `film_XX/raw_clips/` into `film_XX/project/timelines/footage_manifest.json`, extracting keyframes for mandatory visual inspection and Rule 10 location verification:
```bash
.venv/bin/python .agents/skills/footage-editing/scripts/inspect_footage.py film_XX/raw_clips
```
- **Never edit blindly from filenames.** Inspect extracted contact sheets/keyframes AND read every raw-clip Whisper transcript before placing any shot.
- **Substantial Live In-Camera Talk & Playful Personality Curation:** Whenever raw clips contain the filmmaker talking, joking, or goofing around live in the environment, preserve **personality & living memories** (keep funny moments, playful banter, honest reactions, sharp observations, and real stories; cut only dead logistical small talk or wind-ruined mumbling). Tag curated live-talk/personality clips with `"mode": "mode_a_verite"`, `"has_dialogue": true`, and `"live_talk": true`, NEVER mute them (`nat_volume > 0`), and NEVER overlap studio VO or studio VO subtitles over them.
- Mark shaky, pocket-shot, blown-out, or redundant rejects with `"usable": false` (Ruthless Curation — zero quota trap).
- Every non-black, non-motion filmed shot placed in `film_XX/project/timelines/final_edit_plan.json` MUST carry:
  - `"mode"`: `"mode_a_verite"` | `"mode_b_musical"` | `"mode_c_vo"`
  - `"location_tag"` & `"expected_location"` (100% exact match)
  - `"visual_verified": true`
- Every bespoke editorial motion graphic placed in `final_edit_plan.json` MUST carry `"is_editorial_motion": true` and its archetype (`"motion_archetype": "FlightMap" | "HistoricalTimeline" | "HistoricalMapEvolution" | "ArchivalDocumentReveal" | "DocumentHighlight" | "PastVsPresentSplit" | "SplitComparison" | "UrbanSystemExplainer" | "DataDiagram" | "PhotoBoard" | "CutoutHistoricalStaging" | "CutoutTextBehind" | "BespokeChapterOpener" | "MatchCutBridge"`).

### 3. Shared Reference Guides
- [references/storytelling_principles.md](./references/storytelling_principles.md) — Empirical shot-sequencing & 4-shot documentary visual scale grammar.
- [references/editing_style_guide.md](./references/editing_style_guide.md) — Consolidated aesthetic compass synced to `AGENTS.md`.
- [references/explainer_editing_principles.md](./references/explainer_editing_principles.md) — editorial documentary narrative & visual-verbal lock discipline.
- [references/visual_color_principles.md](./references/visual_color_principles.md) — Synced pointer to `color-grading` canonical `assets/color/` pipeline & shot-selection rubric.

### 4. Baseline Assembly Renderer (`scripts/render_docu.py`)
Configured to invoke `tools/validate_film_build.py` and the canonical `assets/color/film_print_grade.py` + `assets/color/warm_negative_film.cube` pipeline with zero quota trap and explicit `fontsdir=` static cinema serif fonts (`Cormorant Garamond`). For complex multi-layer documentaries with custom continuous scene ambience beds and constant-power J/L-cut mixing, build a dedicated `film_XX/project/scripts/render_master.py` importing `assets/color/film_print_grade.py` directly.
