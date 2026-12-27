# Canonical Color Pipeline & Cinematography Shot-Selection Rubric (`color-grading`)

This reference documents our **Canonical Color Grading Pipeline (`assets/color/`)** alongside our **Framing & Shot-Selection Cinematography Rubric** used during Phase 1 footage curation.

---

## 1. Canonical Color Grading Law (Direct Execution — Zero Guessing)

All `film_XX/` projects share ONE exact canonical color pipeline stored in `assets/color/`:
- **Grading Script:** `assets/color/film_print_grade.py` → `build_film_print_grade(input_label, output_label, lut_path)`
- **Primary 3D LUT:** `assets/color/warm_negative_film.cube` (applied tetrahedral at `78%` opacity blend inside `build_film_print_grade`, followed by calibrated warm-highlight / cool-teal-shadow balance, subtle contrast/saturation, rolled highlight shoulder curve, fine temporal grain, and subtle optical softness)
- **Companion Film-Print LUT:** `assets/color/print_film_emulation.cube`
- **DaVinci Resolve Studio Reference:** `assets/color/warm_film_node_tree.md`

### Non-Negotiable Rules
1. **ZERO LUT Generation or Reference Color Matching:** Never synthesize custom `.cube` LUTs (retired `reference_matched.cube` is banned) and never run image-to-image color comparison against reference videos.
2. **ZERO Stacked Competing Creative Grades:** Do not stack extra creative FFmpeg `eq`, `colorbalance`, `curves`, or `vignette` filters on top of `build_film_print_grade`.
3. **Minimal Technical Pre-Prep ONLY:**
   - Tone-map HDR clips (`HLG` / `Dolby Vision` / `PQ`) cleanly to balanced Rec.709 *before* `build_film_print_grade`.
   - Apply gentle technical pre-exposure or neutral white-balance rescue *only* on severely blown-out or severely underexposed raw clips prior to `build_film_print_grade`.
4. **Mandatory Visual Proof:** Export **`film_XX/project/qc/qc_color_proof.jpg`** showing 6 core scenes (Raw Rec.709 vs. Final `build_film_print_grade`) and visually inspect before sign-off.

---

## 2. Cinematography Framing & Shot-Selection Rubric (Ruthless Curation)

Apply this visual rubric during keyframe inspection so ONLY cinema-grade footage enters the timeline (Rule 3 — Ruthless Curation, zero quota trap):

### A. MUST-SELECT Shot Archetypes (High Priority)
1. **Directional Side / Window Light ("Chiaroscuro Depth"):** Shots lit from a single directional window, doorway, or warm street practical with natural shadow falloff rather than flat overhead wash.
2. **Locked-Off Wide Negative-Space Frames ("Tiny Human, Big World"):** Stable wide architectural, landscape, or transit compositions where space and light tell the story — ideal for Mode A Verité, Mode B Musical swells, and earned `4.5s–7.5s` emotional holds.
3. **Tactile Overhead (`90°`) & Macro Ritual Inserts:** Hands interacting with coffee, tickets, transit cards, bags, doors, signage, street food, or notebooks — essential for visual-verbal lock and kinetic `0.8s–2.2s` montages.
4. **Frame-Within-a-Frame, Reflections & Thresholds:** Shooting through doorways, train windows, mirrors, canopies, or foreground silhouettes for effortless 3D depth.
5. **Eye-Level Human Presence:** Candid human expressions, gestures, and street life filmed at eye level.

### B. MUST-REJECT / TRIM-OUT Defects (Ruthless Trash Filter)
- **Flat Overhead Fluorescent Clutter:** Reject ugly washed-out ceiling-lit shots unless irreplaceable live dialogue happens there.
- **Unmotivated Whip-Pans, Focus-Hunting & Gimbal Wobble:** Always trim `in_sec` *after* the camera settles and `out_sec` *before* the hand drops to stop recording.
- **Blown-Out Digital White Skies (`>50%` clipped) or Pocket/Floor Shots:** Cut ruthlessly — never pad the timeline with weak shots.
- **Repetitive Same-Scale Jump Cuts:** Never string identical medium selfie-arm walking clips back-to-back; break scale with tactile close-ups, threshold frames, wide holds, or bespoke editorial motion graphics.
