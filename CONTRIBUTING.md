# Contributing

## Before you open a pull request

```bash
python3 tools/check_repo.py          # links, file names, skill names, syntax (instant)
python3 tools/test_craft_checks.py   # validator self-test (about a minute, needs ffmpeg)
python3 tools/test_frame_order.py    # renderer keeps every frame, in order (seconds)
```

CI runs the same three commands.

If you changed the engine, render the example with `--sheet` and attach the sheet. If you changed the score builder, say what you heard, not only what the numbers say.

## Where things go

| Change | Place |
| :--- | :--- |
| A rule every film must follow | `AGENTS.md`, and a check in `tools/validate_film_build.py` if code can test it |
| How to do one job | That skill's `SKILL.md` or its `references/` |
| A new look | `LOOKS` in `engine/engine.js`, plus the list in `render_layered.py` |
| A new entrance or mark | `engine/engine.js`, plus a line in the skill's API notes |
| A new sound effect or music bridge | `tools/build_score.py` |

## Ground rules

- The engine stays deterministic: every frame is a function of time. No `Math.random()`, no timers.
- Do not add footage, music, fonts or LUTs unless their licence allows redistribution. Credit them in `docs/ATTRIBUTION.md`.
- Describe techniques, not people or channels. Names belong in the attribution file.
- A validator check needs a passing and a failing case in `tools/test_craft_checks.py`.
