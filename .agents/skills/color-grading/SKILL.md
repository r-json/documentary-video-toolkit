---
name: color-grading
description: >-
  Specialist color grading sub-skill orchestrated by documentary-production.
  Directly executes the canonical color grading pipeline in assets/color/
  (film_print_grade.py -> build_film_print_grade + warm_negative_film.cube + companion
  print_film_emulation.cube + warm_film_node_tree.md), handles
  minimal technical HDR->Rec.709 & severe exposure/WB pre-prep ONLY, and generates
  the mandatory 6-scene qc_color_proof.jpg visual proof. Zero LUT generation, zero
  reference color comparison, zero competing creative color filters.
---

# Cinema Colorist — Canonical Color Pipeline (`color-grading`)

Specialist **Rule 7 (Color)** sub-skill orchestrated by [`documentary-production`](../documentary-production/SKILL.md).

**MANDATORY Pre-Grade Reading:**
- [`assets/color/film_print_grade.py`](../../../assets/color/film_print_grade.py) — Canonical FFmpeg grading function `build_film_print_grade(input_label, output_label, lut_path)`.
- [`assets/color/warm_film_node_tree.md`](../../../assets/color/warm_film_node_tree.md) — Canonical DaVinci Resolve node-tree reference.
- [references/visual_color_principles.md](./references/visual_color_principles.md) — Canonical color execution law + framing/shot-selection cinematography rubric.

---

## 1. Canonical Color Assets (Single Source of Truth — ZERO Guessing)

All films (`film_01`, `film_02`, ...) MUST use the same color assets, all stored in **`assets/color/`**:
- **Primary FFmpeg Pipeline:** `assets/color/film_print_grade.py` → `build_film_print_grade(input_label, output_label, lut_path)`
- **Primary 3D LUT:** `assets/color/warm_negative_film.cube`
- **Original look:** if `assets/color/gold_200.cube` (Presetpro, downloaded by the user, see `docs/ATTRIBUTION.md`) is present, `build_film_print_grade` uses it automatically with its own settings. Pass the primary LUT path as usual. Never commit that file.
- **Companion Film-Print LUT:** `assets/color/print_film_emulation.cube`
- **DaVinci Resolve Reference:** `assets/color/warm_film_node_tree.md`

### Strictly Banned (Programmatically Blocked by `tools/validate_film_build.py`)
- **NEVER** run image-to-image color comparison against inspiration videos.
- **NEVER** invent a new LUT per film or per clip. The two shipped LUTs come from `assets/color/make_luts.py`; to use another look, replace `warm_negative_film.cube` with any Rec.709 `.cube` under the same name.
- **NEVER** guess or stack extra competing creative FFmpeg `eq` / `colorbalance` / `curves` / `vignette` filters on top of `build_film_print_grade`.

---

## 2. Exact 3-Step Execution Workflow

### Step 1 — Minimal Technical Pre-Prep ONLY (Before `build_film_print_grade`)
Inspect `film_XX/project/timelines/footage_manifest.json` (`is_hdr`, `color_transfer`, `pix_fmt`) and keyframes:
1. **HDR → Rec.709 Normalization:** Cleanly tone-map any Apple HLG (`arib-std-b67`) / Dolby Vision / PQ (`smpte2084`) phone clip to balanced Rec.709 (`zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`) *before* `build_film_print_grade`.
2. **Severe Exposure / WB Technical Rescue ONLY:** Apply gentle pre-exposure or neutral white-balance correction *exclusively* to clips that are glaringly blown out or severely underexposed prior to feeding balanced Rec.709 input into `build_film_print_grade`. Leave properly exposed clips completely untouched before `build_film_print_grade`.
3. **Editorial Motion Graphics Harmonization:** Synthetic editorial motion graphics rendered by `layered-motion-engine` use warm archival matte tones (`#1A1714`, `#ECE4D5`, `#F3EFE6`) harmonized to `film_print_grade.py` so cuts between live footage and graphics feel seamless.

### Step 2 — Direct Execution of `assets/color/film_print_grade.py`
In every project render script (`film_XX/project/scripts/<renderer>.py`), import and execute `build_film_print_grade` directly:
```python
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "assets" / "color"))
from film_print_grade import build_film_print_grade

LUT_PATH = REPO_ROOT / "assets" / "color" / "warm_negative_film.cube"
color_filter = build_film_print_grade("v_prepped", "v_graded", LUT_PATH)
```

Or grade a standalone clip / generate the 6-scene proof sheet via [scripts/colorist_pipeline.py](./scripts/colorist_pipeline.py):
```bash
# Apply the canonical pipeline to a video
.venv/bin/python .agents/skills/color-grading/scripts/colorist_pipeline.py \
  --apply film_XX/exports/raw_cut.mp4 --output film_XX/exports/graded_master.mp4

# Export mandatory 6-scene Raw Rec.709 vs Final build_film_print_grade proof sheet
.venv/bin/python .agents/skills/color-grading/scripts/colorist_pipeline.py \
  --proof film_XX/raw_clips --output film_XX/project/qc/qc_color_proof.jpg
```

### Step 3 — Mandatory 6-Scene Color Proof Inspection (`qc_color_proof.jpg`)
Before full render sign-off (Rule 8):
1. Export **`film_XX/project/qc/qc_color_proof.jpg`** showing **6 core scenes** side-by-side (**Raw Rec.709** vs. **Final `build_film_print_grade` + `warm_negative_film.cube`**).
2. Visually inspect `film_XX/project/qc/qc_color_proof.jpg` via `read_file` to confirm zero HDR clipping, clean natural skin tones, balanced exposure across mixed cameras, and consistent warm negative film print cohesion.
