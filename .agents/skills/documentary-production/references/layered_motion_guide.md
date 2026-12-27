# Layered Editorial Motion Guide

The craft standard for every motion graphic, title and animated sequence. Built with [`layered-motion-engine/engine/`](../../layered-motion-engine/engine/), checked by `tools/validate_film_build.py` (check 13). Music and sound: [`dynamic_music_architecture.md`](./dynamic_music_architecture.md).

**Where this wins.** If an older reference in this repo asks for motion blur on graphics, a flat ground with no shadows, or a dead-still hold, this file replaces it. Everything else still stands: real evidence over drawings, 1-2 px lines, baseline-mask reveals, generous empty space, titles directly on live film, the canonical colour pipeline and the Cormorant subtitles.

---

## 1. Decide before you build

1. **Voice first.** Lock `vo_master.wav`, take word times from `vo_master_transcript.json`. Every entrance, mark and musical hit is placed on a word or a breath, never on a round number.
2. **One sentence, one visual job.** For each sentence write: what must the viewer *see* to believe this? Real document, real photo, real map, real place. If two ideas fight in one frame, cut one or make two scenes.
3. **Name materials, never a style.** "editorial style" is not a direction. Write: *cream cotton paper, torn white core edges, one red card, charcoal ink, tabletop light from the left*.
4. **Lock the palette.** Muted neutrals plus ONE accent per film or chapter.
5. **At most one label per scene,** 2-6 words, never repeating the narration.
6. **Know when not to.** This look explains. It does not improve a person speaking honestly to camera, and collage alone is only an imitation. Live talk and vulnerable lines stay on real film.

## 2. Depth: six layer jobs in one 3D world

| Layer | Job | Typical z | Rule |
| :-: | :--- | :-: | :--- |
| 0 | Living ground | screen | Six paper textures, 2.5 changes a second, flipped at random. Never a dead solid colour |
| 1 | Set: wall, table, map, hills | -1100 to -250 | Real planes at real angles |
| 2 | Subjects and cutouts | -650 to 100 | Two shadows each: tight contact plus wide soft. They fall on whatever is behind |
| 3 | Words and hand marks | on their surface | Give text the same rotation as the wall, table or strip it sits on, a few units in front |
| 4 | Foreground: torn edges, passing objects | 450 to 650 | Moves fastest. Frames the shot, never covers the point |
| 5 | Optics | screen | Fine grain, colour fringing at the edges only, vignette with a clear centre, light from one side |

- Use at least four jobs at three depths. An overlay on live film needs two, because the film is the ground.
- Marks (circle, underline, highlight, arrow, note) belong to the element they mark, so they hold perspective with it.
- **The camera never stops.** Slow drift under everything, plus a planned push or orbit that starts and settles with the voice. A hold means the *graphics* hold; the camera still breathes.

## 3. Cadence: graphics on twos, film at 24

- Live footage: 24 fps, always. Never step footage.
- Graphics, cutouts, reveals, marks and lower thirds: **12 fps poses, no motion blur**. In a 30 fps film use **15**, because 12 does not divide 30 and stutters 3-2-3-2.
- The camera moves at full rate. Stepped paper under a smooth camera is what reads as handmade.
- Between poses a sheet shifts under 1 px and about 0.1 degree. More looks like a fault.
- **Landing:** fast in, one small overshoot, settle. No cartoon bounce.
- **Assembly:** one element at a time, each on its word. Never more than two on the same frame. Phrase it: uneven gaps, like speech.
- **Reveals are uneven:** torn edge advancing with a ragged front, ink that hesitates, highlighter with a rough end. For lower thirds the paper rips open first and the text follows 2-4 poses later.

## 4. Materials and evidence

- **Type is always set in code.** Never let an image model draw words. Scene type: `assets/fonts/editorial/` (Barlow Condensed Bold for headlines, Instrument Serif for editorial voice, Reenie Beanie for handwriting, Caveat Brush for marker). **Cormorant Garamond Medium is for bottom subtitles only.**
- **Cutouts:** `rembg` or SAM2 for real photos, 1-2 px edge clean-up, then a torn or crisp paper edge. If a prop must be generated: flat `#00FF00` behind it, no shadow, no gradient, no green on the subject, no text. Real people and places are never generated.
- **Every on-screen fact** (year, number, border, quote) has its source in `production_blueprint.md`.
- Rigid things stay rigid. Buildings, tools and documents do not wobble or stretch.

## 5. Five looks

| # | Name (`--look`) | Materials | Use for |
| :-: | :--- | :--- | :--- |
| 1 | Black & White Archival `bw_archival` | Mono photos, ink notes, hard light, yellow highlighter | War, law, memory, origins |
| 2 | Colour Collage `colour_collage` | Photo cutouts on cream paper, torn edges, one bold accent | Culture, food, people, essays |
| 3 | Colour Print / Editorial `colour_print` | Halftone print, crisp type, maps and diagrams | Policy, systems, data |
| 4 | Paper-Cut Diorama `papercut` | Construction paper and card in a shadow box | Landscape, change over time |
| 5 | Full 3D Camera Scenes `full_3d` | Rooms, streets and walls the camera travels through | Evidence walls, places, chapter turns |

One look per film, or one per act if the act is a different world. Change `--accent`, not the whole palette.

## 6. Transitions with a reason

Use one only when the **argument, place or emotional chapter** changes. Expect 3-4 in a short film. Everything else is a cut.

- **Tracking move:** both scenes stand in the same 3D world. Speed peaks exactly on the cut, and a short blur rises and falls inside the middle of the move. This is the only blur allowed on graphics.
- **Torn-paper peel or rip:** the incoming scene is under the outgoing sheet.
- Every `track()` call needs a `why`. The validator rejects an empty one.

## 7. The build loop

```bash
E=.agents/skills/layered-motion-engine/engine/render_layered.py
.venv/bin/python $E scene.js --out film_XX/project/motion/M1.mp4 --look 4 --cues cues.json --sheet   # 1. storyboard
.venv/bin/python $E scene.js --out ... --draft                                                       # 2. 360p rough, judge rhythm at full speed
.venv/bin/python $E scene.js --out ...                                                               # 3. 1080p + M1.motion.json
```

1. Build **one hero scene** first, usually the hardest. Do not start the rest until it holds up.
2. Put its sheet beside a frame from `reference_videos/editorial_explainers/` and answer in writing: **What looks flat or AI-made? What is missing in depth, texture, sound or music?**
3. Fix notes in this form: *element, time, what is wrong, the new value*. One change at a time.
4. Assemble the whole film at low resolution with sound before any master.
5. Score the ten dimensions of the [art-director rubric](../../layered-motion-engine/references/art_director_rubric.md). Under 8 anywhere means rebuild.
6. If the user asked for a full autonomous render, do all of this yourself and show the sheets with the result instead of stopping at each step. Rule 8 sign-off still applies unless they waived it.

The validator proves depth, cadence and camera life. It cannot tell whether a picture is good. That is steps 2 and 5.

## 8. Tells of a default AI edit

Everything enters together, everything has the same duration, opacity-only fades, smooth 60 fps paper, one collage image sliced up, text floating flat over a 3D scene, a camera that stops, gradients and glows, a transition on every cut, silence under moving paper, one track from start to end.

## Sources

Credited in [`docs/ATTRIBUTION.md`](../../../../docs/ATTRIBUTION.md).
