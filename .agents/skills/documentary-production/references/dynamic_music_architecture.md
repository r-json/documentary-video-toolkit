# Dynamic Music Architecture & Tactile Sound

How the score moves. Built with `tools/build_score.py`, measured with `tools/music_analysis.py`, checked by `tools/validate_film_build.py` (checks 14 and 15).

---

## 1. What we measured

Two explainer playlists, 68 films requested, **46 analysed** (YouTube refused the other 22). Narration sits in the centre of the mix, so left-minus-right leaves mostly music.

| Median per film | General explainers (28) | Music explainers (18) |
| :--- | :-: | :-: |
| Clear changes in the music | 2.0 a minute | 2.7 a minute |
| Typical section | 20 s | 16 s |
| Longest unchanged stretch | 76 s (max 138) | 75 s (max 161) |
| Distinct movements | 4.5 | 14.5 |
| Drops to near silence | 1.5 a minute | 3.9 a minute |
| Length of a drop (middle half) | 0.6-1.8 s | 0.7-2.3 s |
| Loud-to-quiet range | 14 dB | 24 dB |

**Use the general explainers as the target.** The music films are about songs, so many of their changes are the subject being quoted, not the score.

**Cuts against musical accents, 7 films.** Share of cuts within 0.1 s of an accent, against the same cuts shifted at random:

| | Cuts on accent | By chance |
| :--- | :-: | :-: |
| Film A | 10% | 11% |
| Film B | 20% | 23% |
| Film C | 17% | 17% |
| Film D | 16% | 15% |
| Film E | **37%** | 25% |
| Film F | 14% | 19% |
| Film G | 15% | 10% |

Only one is clearly above chance. **In narrated passages these films cut on the voice, not the beat.** So: words lead under narration, and beat cutting is saved for sequences with no voice, where it can be felt.

**Changes and silence.** Music changes sat near a level dip more often than chance in 5 of 7 films, clearly in 3 (Film F 91% against 22%). Dropping out is a common way to turn, not the only one.

**Limits of this method.** Wide sound effects leak into the side signal. It detects a change of colour, harmony or density, not who is playing. It cannot name a riser, reverse swell or tape stop with confidence, so section 3 comes from craft sources and our own tests, not from these numbers.

## 2. Four moods and a choice

| Mood | Sounds like | Resting level | Picture |
| :--- | :--- | :-: | :--- |
| `curious` | Plucks, pizzicato, marimba, ticks, soft bass pulse | -3 dB | Questions, maps, documents |
| `kinetic` | Crisp percussion, driving rhythm | 0 dB | Montage and travel, cut on beats and bars |
| `intimate` | No drums. Sparse piano, low cello, pads | -7 dB | Realisations, confession |
| `payoff` | Organic layers building to release | +2 dB | The thesis landing |
| `silence` | Room and voice only | none | The line that matters most |

Write the film's **energy arc** before choosing tracks, for example `curious > kinetic > curious > intimate > silence > payoff`. Then change *within* an act too: strip a layer, drop out, come back lighter.

**Instrumental law.** Under narration: no singing, humming, choir, chant, breath or voice-like pads. Listen to the whole excerpt, then set `instrumental: true`. No tool here can hear this for you.

## 3. Six ways to turn

Never fade one track out while another fades in for no reason. Every cue names its bridge:

| `bridge_in` | What happens | Use when |
| :--- | :--- | :--- |
| `drop` | Music stops dead, 0.8-2.5 s of room and voice, new cue enters on the word | Before a reveal, a punchline, a hard truth |
| `hit` | Low muted thump on the cut, old cue choked, new one starts on it | Chapter turn, tracking move |
| `swell` | The new cue's own opening, reversed, rising into it | Anticipation, going back in time |
| `ambient` | A train, rain, airport hum or air covers the handover | The place changes |
| `overlap` | Equal-power crossfade, only if the cues share a key | Same feeling, new colour |
| `open` | First cue of the film | Once |

`drops` cut a hole inside a cue. Aim for one drop every 1-2 minutes and spend the best on the best line.

**Beat lock (no-voice sequences only).** Frame of beat *n* = first beat + round(*n* × 60 / BPM × fps). Round from the start each time so error never builds up. Cut on phrases of 2, 4 or 8 beats, not on every beat. Camera pushes and tracking moves peak on the bar line.

## 4. Tactile effects

Every movement has a sound within **one frame**, quiet enough to feel rather than notice.

| Movement | Effect | Peak |
| :--- | :--- | :-: |
| Rip, torn reveal | `paper_rip` | -20 dB |
| Slide, fold, peel | `paper_slide`, `paper_fold`, `page_flip` | -22 to -24 |
| Card drop, small pop | `card_thud`, `soft_pop` | -20, -25 |
| Highlighter, pen | `marker_sweep`, `pencil_scratch` | -24, -27 |
| Photo, tick | `shutter`, `soft_click` | -22, -26 |
| Camera push | `air_whoosh` | -25 |
| Chapter shift | `sub_thump` | -16 |

The engine writes each scene's effects into `M1.motion.json`, and `build_score.py` places them in film time. All are synthesised, so there is nothing to license. Real recorded foley can replace any of them.

## 5. Build and mix

```bash
python3 tools/build_score.py film_XX/project/timelines/music_cues.json \
  --plan film_XX/project/timelines/final_edit_plan.json --motion film_XX/project/motion \
  --out film_XX/audio/stems          # music.wav, sfx.wav, sfx_events.json
python3 tools/music_analysis.py film_XX/audio/stems/music.wav
```

The cue sheet format is at the top of `tools/build_score.py`. Stems are **not ducked**. The film mixer then ducks music under the voice, removes it under live talk, adds the continuous ambience beds, 300-750 ms constant-power crossfades and J/L-cuts, and masters in two passes to -14 LUFS, -1.8 dBTP.

## 6. What the validator blocks (films of 3 minutes or more)

Fewer than 4 cues or 3 moods; any cue without a bridge or an `instrumental` confirmation; fewer than 3 distinct movements *heard in the stem*; more than 150 s without a change; under 6 dB of movement; fewer drops than one per 3 minutes (minimum 2); a graphic movement with no effect within a frame, or an effect that cannot be heard.

These floors are loose. Of the 38 reference films over 3 minutes, 2 would miss the drop count and 2 the 150 s limit. **Passing means "not flat", not "good".** Listen to the film.
