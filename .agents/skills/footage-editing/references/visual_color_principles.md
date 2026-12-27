# Canonical Color Pipeline & Shot-Selection Rubric (Synced Pointer)

This reference is synced 1-to-1 with **[`color-grading/references/visual_color_principles.md`](../../color-grading/references/visual_color_principles.md)** and **Rule 7 of [`AGENTS.md`](../../../../AGENTS.md)**.

- **Canonical Color Pipeline:** Directly import and execute **`assets/color/film_print_grade.py`** (`build_film_print_grade`) + **`assets/color/warm_negative_film.cube`** (companion `assets/color/print_film_emulation.cube`, DaVinci reference `assets/color/warm_film_node_tree.md`).
- **Strictly Banned:** Zero custom LUT generation, zero retired `reference_matched.cube`, zero reference image-to-image color comparison, zero extra creative FFmpeg color filters stacked on top of `build_film_print_grade`.
- **Technical Pre-Prep ONLY:** HDR → Rec.709 tone-mapping + gentle technical pre-exposure/WB rescue exclusively on glaringly blown-out or severely underexposed clips prior to `build_film_print_grade`.
- **Mandatory Proof:** Export **`film_XX/project/qc/qc_color_proof.jpg`** (6 core scenes Raw Rec.709 vs Final `build_film_print_grade`) and visually inspect before full render sign-off.

See [`color-grading/references/visual_color_principles.md`](../../color-grading/references/visual_color_principles.md) for the complete Framing & Shot-Selection Cinematography Rubric (directional light, wide negative space, tactile macro inserts, frame-within-frame depth, and ruthless rejection of shaky/fluorescent/blown-out shots).
