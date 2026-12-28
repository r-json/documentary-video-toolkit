# Documentary Video Toolkit

[![checks](https://github.com/r-json/documentary-video-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/r-json/documentary-video-toolkit/actions/workflows/ci.yml)

Agent skills and Python tools for making documentary films with an AI coding agent. It covers research, script, motion graphics, score, colour, subtitles and a check before the final render.

The core is a **motion engine that renders paper-style 3D scenes from code**, and a **score builder that writes music changes and sound effects from a cue sheet**. Both work on their own, without an agent.

![The motion engine](docs/images/engine.gif)

## Quick start

You need Python 3.10+, `ffmpeg` and Git. Written and tested on Linux.

```bash
git clone https://github.com/r-json/documentary-video-toolkit.git
cd documentary-video-toolkit
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium
```

Render the example as a storyboard:

```bash
.venv/bin/python .agents/skills/layered-motion-engine/engine/render_layered.py .agents/skills/layered-motion-engine/engine/examples/layered_scene.js --out scene.mp4 --look 4 --sheet
```

This writes `scene_sheet.jpg`. Use `--draft` for a 360p video, or neither flag for 1080p.

## Motion engine

A scene is one JavaScript function. You place paper, photos and words in 3D space, and move one camera through them.

```js
window.SCENE = (S, { add, camera, at }) => {
  S.dur = 6; const L = S.look;
  add({ id: 'wall', layer: 1, z: -900, w: 4000, h: 2200, fill: L.tones[3] });
  add({ id: 'card', layer: 2, x: -300, z: -300, w: 700, h: 500, torn: 12, fill: L.card, enter: { at: 0.5, how: 'drop' } });
  add({ id: 'word', layer: 3, x: 350, z: -280, w: 700, h: 200, text: 'sold twice', size: 150, wordsAt: [at('sold'), at('twice')] });
  camera([0, { z: 1800, ry: -3 }], [6, { z: 1450, ry: 2, x: 60 }]);
};
```

- **Five looks:** archival, collage, print, paper-cut, full 3D (`--look 1-5`), with one accent colour (`--accent`).
- **Handmade cadence:** graphics hold each pose for two frames while the camera moves on every frame.
- **Voice timing:** `at('word')` returns when a word is spoken, from a JSON file passed with `--cues`.
- **Same input, same frames.** Frames can render in parallel and in any order.
- **Overlays:** `--alpha` writes a transparent `.mov` to lay over footage.

![Five looks](docs/images/looks.jpg)

*Top row: looks 1, 2, 3. Bottom row: looks 4 and 5, then look 2 in the second scene.*

Full API: [layered-motion-engine/SKILL.md](.agents/skills/layered-motion-engine/SKILL.md)

## Score builder

```bash
.venv/bin/python tools/build_score.py music_cues.json --out stems/
.venv/bin/python tools/music_analysis.py stems/music.wav
```

The cue sheet lists your own music files, a mood for each, and how each one hands over to the next: a drop to silence, a hit, a reverse swell, ambient cover or a same-key overlap. Twelve paper and pen effects are synthesised, so there is nothing to license. The format is at the top of [`tools/build_score.py`](tools/build_score.py).

## Colour

The original look is built around the **Gold 200 LUT by [Presetpro](https://www.presetpro.com/)** (© 2022 Tim Martin and Presetpro.com). Their terms don't allow passing the file on, so get it from them:

1. Download "Gold 200 LUT" free from [Presetpro's LUT page](https://www.presetpro.com/best-free-luts-lookup-tables-in-2024/).
2. Save the `.cube` file as `assets/color/gold_200.cube`.

Every grade then uses it, with the original settings. Git ignores the file. Without it, the toolkit uses a similar LUT of its own, so everything still runs.

## Use it with an agent

`AGENTS.md` holds the rules. `CLAUDE.md` and `.claude/skills` point Claude Code at the same files. On Windows, Git may check out `.claude/skills` as a text file; copy `.agents/skills` there instead.

```bash
python3 scripts/new_film.py my_topic     # creates film_01_my_topic/
```

Add footage to `raw_clips/` and tell your agent the topic. A prompt template is in [WORKFLOW.md](WORKFLOW.md), section 2B.

| Skill | Job |
| :--- | :--- |
| [`documentary-production`](.agents/skills/documentary-production/SKILL.md) | Runs the whole production |
| [`documentary-scriptwriting`](.agents/skills/documentary-scriptwriting/SKILL.md) | Research, script, blueprint |
| [`footage-editing`](.agents/skills/footage-editing/SKILL.md) | Index, choose and assemble clips |
| [`editorial-art-direction`](.agents/skills/editorial-art-direction/SKILL.md) | Titles, type, restraint |
| [`layered-motion-engine`](.agents/skills/layered-motion-engine/SKILL.md) | Motion graphics |
| [`color-grading`](.agents/skills/color-grading/SKILL.md) | One fixed colour pipeline |
| [`youtube-launch-kit`](.agents/skills/youtube-launch-kit/SKILL.md) | Titles, thumbnails, teasers |
| [`new-film`](.agents/skills/new-film/SKILL.md) | Short command to start |

The rules are strict and opinionated on purpose. Edit `AGENTS.md` to change the voice, language or limits.

## Layout

```text
AGENTS.md            the ten production rules
WORKFLOW.md          the process, step by step
.agents/skills/      one folder per skill; the engine is in layered-motion-engine/engine/
assets/              fonts, paper textures, map data, colour LUTs
scripts/             start a film, analyse reference videos, fetch music
tools/               validator, score builder, music analysis, checks
```

## Limits

- The engine draws 16:9 at 1920×1080. There is no vertical layout yet.
- It has been tested on short scenes, not on a full-length film.
- The validator can tell that a film is layered, varied and in sync. It cannot tell whether it is good.
- `scripts/fetch_public_domain_music.py` trusts licence labels typed in by uploaders. **Check who owns a track before you publish with it.**

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE). The fonts keep their own SIL Open Font License ([texts](assets/fonts/licenses)), and the map data is public domain. Credits are in [docs/ATTRIBUTION.md](docs/ATTRIBUTION.md).
