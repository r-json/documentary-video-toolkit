# Storytelling, Pacing & Strictly English Narration DNA

Distilled empirically from **Group 1 (`5` long-form documentaries, `183 minutes` / `2,579` scene cuts analyzed)** in `work/reference_analysis/reference_metrics.json` and `work/reference_analysis/group1_transcripts_digest.md`, cross-calibrated with **Group 3 (`6` field explainers)**.

Every rule in this document is a hard editing benchmark derived from real measured cuts, silence intervals, and spoken beats—never generic filmmaking platitudes.

---

## 1. Exact Pacing & Breathing Room Benchmarks

### Measured Reference Baselines (`Group 1`)
- **story_01:** Cold Open ASL `1.76s` → Body ASL `4.22s` → Outro ASL `3.75s` | Active WPM `159.9` | `34` silent holds `>= 3s` (peak swell `32.99s`).
- **story_02:** Cold Open ASL `2.50s` → Body ASL `4.05s` → Outro ASL `4.50s` | Active WPM `149.9` | Breathing Room `20.61%` | `37` holds `>= 3s` (peak swells `52.09s`, `47.24s`).
- **story_03:** Cold Open ASL `3.75s` → Body ASL `4.60s` → Outro ASL `2.65s` | Active WPM `164.6` | Post-hook silent swell `31.51s` right at `0:24–0:56`.
- **story_04:** Cold Open ASL `2.00s` → Body ASL `3.99s` → Outro ASL `9.00s` | Active WPM `157.7` | Breathing Room `23.68%` | `34` holds `>= 3s` (peak `43.93s`).
- **story_05:** Cold Open ASL `5.00s` → Body ASL `4.93s` → Outro ASL `3.75s` | Overall WPM `79.3` (Active `143.7`) | **Breathing Room `44.81%`** (`49` holds `>= 3s`, opening `84.92s` VO-free sequence).

### Mandatory Target Benchmarks for `./raw_clips` Edits

| Structural Section | Target ASL (Avg Shot Length) | Cut Density | Narration / Silence Ratio | Exact Audio & VO Behavior |
| :--- | :---: | :---: | :---: | :--- |
| **`cold_open` (`0:00–0:25`)** | **`1.8s – 2.6s`** | `22–30` cuts/min | `55%` spoken / `45%` raw ambient | First `3.5s–6.0s` MUST be VO-free diegetic ambience or 1 raw candid soundbite before VO enters. |
| **`intro` (Act 2)** | **`3.5s – 4.5s`** | `13–17` cuts/min | `50%` spoken / `50%` breathing | Decelerate ~2x slower than Cold Open immediately after title/Chapter 01 card (`4.0s–8.0s` music/ambient hold). |
| **`build_up` (Act 3)** | **`4.0s – 4.8s`** | `12–15` cuts/min | `60%` spoken / `40%` breathing | Alternate 2–3 tight VO beats with `3.5s–9.0s` un-narrated motion/environment sequences + protected candid dialogue. |
| **`climax` (Act 4)** | **`4.8s – 8.0s`** | `8–12` cuts/min | **`<= 25%` VO / `>= 75%` pure cinema** | Drop narration out for a sustained **`12s–30s` emotional/visual swell**. |
| **`outro` (Act 5)** | **`4.5s – 7.5s`** | `8–13` cuts/min | 1 closing beat + trailing silence | Hold penultimate or final horizon/still frame `5.0s–8.0s`. |

- **Global Breathing Room Rule:** **`35.0% – 45.0%` of total runtime** must be `breathing_room: true` (`vo_caption: ""`), matching the most personal reference film's `44.81%` personal-film ratio so personal film footage breathes like cinema rather than a rushed travel recap.
- **Exact VO Stop-Triggers (When VO MUST Shut Up):**
  1. **First `3.5s–6.0s` of `0:00`:** Every single Group 1 video has a measured `3.96s – 9.12s` VO-free opening gap (`01`: `3.96s`, `02`: `5.28s`, `03`: `9.12s`, `04`: `4.32s`, `05`: `84.92s`). Never start speaking at `0:00.0`.
  2. **Post-Hook Drop (`~0:22–0:35`):** Right after the Cold Open central question lands, insert a **`4.0s–8.0s` VO-free musical/visual swell**.
  3. **Post-Pivot Landing (`2.5s–5.0s`):** Every heavy realization line MUST be followed immediately by at least one un-narrated shot (`>= 3.0s`) so the line echoes over ambient sound + BGM swell (`40%`).
  4. **Threshold / Transit Moments:** Vehicle windows, walking through doorways, waves, rain, footsteps, or crowds reacting—let natural audio + music carry for `4.0s–10.0s`.

---

## 2. The Distilled Cold Open Hook Formula (`0:00 – 0:25`)

Across the strongest hooks in Group 1 (`story_01`-`story_03`) and Group 3 (`04`-`06`), the first 25 seconds obey a **4-Beat "Diegetic Friction → Stakes → Internal Question → Swell" Architecture**:

1. **Beat 1 (`0:00 – 0:05`) — Raw Diegetic Entry (*Zero VO*):**
   - Start mid-motion or mid-tension with crisp natural audio (`85%–100%` nat volume): footsteps on gravel, wind across an empty street, car door shutting, or a 3–5 word candid in-camera murmur (*"This is the border. No more cameras."* — `story_02` at `0:05`).
2. **Beat 2 (`0:05 – 0:13`) — Concrete Present-Tense Anomaly (`1–2` rapid shots, `1.8s–2.4s` ASL):**
   - Name the exact physical place or strange visual contrast on screen in plain English—never abstract philosophy (*"We're driving through a river right now"* / *"At five in the morning, this road is supposed to be packed."*).
3. **Beat 3 (`0:13 – 0:22`) — Personal Stakes & One Unanswered Question:**
   - Pivot from external observation to internal human stakes in one razor-sharp question (*"I couldn't stop asking myself: why on earth did I come here?"* — `story_02` at `0:26`).
4. **Beat 4 (`0:22 – 0:28`) — The Title / Chapter Breather (`breathing_room: true`):**
   - Cut VO completely. Let BGM swell from `13%` → `40%` over a striking wide composition (and optional `CHAPTER 01` card).

---

## 3. Strictly English Narration Voice & Style Guide

- **Language Lock:** Pick one narration language and stay in it. The default is English; change it here and in `AGENTS.md` Rule 2.
- **Cadence Paradox (Crucial Empirical Finding):**
  - When speaking, deliver at a natural, conversational **`145 – 158 WPM` active cadence** (Group 1 median `157.7 WPM`; Group 3 median `157.85 WPM`). Never write stilted, pretentious trailer-voice fragments meant to be read slowly.
  - Achieve the contemplative **`80 – 105 WPM` overall runtime density** by separating crisp sentences with generous **silent breathing-room cuts**.
- **Sentence Length & Vocabulary:**
  - Target **`8 – 14 words` per VO caption beat** (hard ceiling: `16` words; `story_01` averaged `7.9` words/beat, `story_05` median `12.0` words, explainer median `13.0` words).
  - Concrete Anglo-Saxon nouns and physical verbs (`crossed`, `walked`, `quiet`, `rusted`, `waited`, `empty`, `hands`) over Latinate/AI abstractions (`embarked`, `navigating`, `testament`, `tapestry`, `profound`, `tranquility`).
- **Emotional Register:** First-person observational honesty—curious, understated, self-aware, willing to admit doubt (*"Maybe this was a mistake."*), never preaching or congratulating yourself.

### Seamless VO ↔ Silence / Dialogue Handoff Rules
1. **VO → Candid Dialogue Handoff (The Setup-Step-Back):**
   - End the VO beat `0.4s–0.8s` *before* the cut or person's mouth opens, naming only context if needed (*"Then he pointed to the corner building."* → `[CUT to live audio, 0% VO, BGM ducks to 13%]`). Never summarize what a person is about to say on camera.
2. **Candid Dialogue → VO Return (The Reaction Hold):**
   - After a real human finishes speaking, hold `1.5s–3.0s` of silent reaction or ambient room tone *before* VO resumes with a short reflective observation.
3. **VO → Music Swell Handoff (The Incomplete Thought Landing):**
   - End a VO block on a concrete image rather than a moral conclusion, then cut directly to a wide/motion shot with `breathing_room: true` so the music finishes the emotion.

### 7 Reusable Structural English Writing Templates (Distilled from Group 1 & Group 3)

Use these **structural skeletons** (adapting 100% to actual visual facts in `./raw_clips`, never copying reference topics):

1. **The Mid-Crossing Self-Doubt Hook**
   - *Pattern:* `As I [physical action into new space], I couldn't stop asking myself: [short honest question]?`
   - *Example:* `"As the last streetlights faded behind us, I kept asking myself why I waited this long."`
2. **The Three-Layer Human Archaeology Realization**
   - *Pattern:* `It slowly dawned on me that every [object A] was once [human meaning A], and every [object B] was [human meaning B].`
   - *Example:* `"Every shuttered storefront here was once somebody's morning routine, and every quiet porch held a whole history."`
3. **The Present-Tense Anomaly Stop**
   - *Pattern:* `Pause here for a second. Right now, I'm standing [concrete location], and [unexpected detail in frame].`
   - *Example:* `"Look at the platform clock. It's six in the morning, and not a single commuter is waiting."`
4. **The Sensory Contradiction Beat**
   - *Pattern:* `It doesn't [look/sound/feel] how you'd expect. Up close, it's [grounded sensory detail].`
   - *Example:* `"Up close, the coast isn't postcard-quiet at all. You hear the wind long before you see the water."`
5. **The Scale-Zoom Funnel**
   - *Pattern:* `From a distance, it looks like [wide impression]. Move closer, and you notice [small human detail].`
   - *Example:* `"From the highway, the ridge looks completely empty. Walk ten minutes uphill, and a whole neighborhood appears."`
6. **The Unplanned Detour Pivot**
   - *Pattern:* `I came here expecting [initial assumption]. Then [specific small moment on screen] changed the afternoon.`
   - *Example:* `"I planned to shoot for twenty minutes and leave. Then the rain trapped everyone under the same tin roof."`
7. **The Quiet Forward-Looking Closing Line**
   - *Pattern:* `Some things you can't figure out from a screen—you just have to show up, stay quiet, and pay attention.`
   - *Example:* `"Nothing on my calendar was solved today—but for the first time in months, the noise finally stopped."`

---

## 4. Scene Sequencing & J/L-Cut Grammar (From Group 1 `3x3` Contact Sheets)

1. **The 4-Shot Documentary Sequence Cycle (`Wide → Threshold/Motion → Tactile Close-Up → Human Reaction`):**
   - Never string together 4 eye-level medium shots in a row. Inspect `work/frames/` to build sequences in deliberate scale steps:
     - **Shot A (Scale / Geography Wide):** Establish light, weather, and negative space (`3.8s–6.0s`).
     - **Shot B (Transit / Frame-Within-Frame):** Looking through a car window, doorway, mirror, or walking POV (`2.8s–4.2s`).
     - **Shot C (Tactile Macro / Action Detail):** Hands holding coffee, luggage wheel, signage, water, notebook, camera gear (`2.0s–3.5s`).
     - **Shot D (Intimate Human Face / Eye-Level Moment):** Candid reaction, conversation, or quiet gaze (`3.5s–6.5s`).
2. **Eye-Level Respect Rule:**
   - When cutting to people, children, animals, or seated subjects, favor camera angles at *their* eye level (observed in `story_02` `28:40` crouching to kids' height & `story_01` `21:48` seated café table) rather than lazy standing chest-height downward angles.
3. **J-Cut & L-Cut Audio Continuity:**
   - **J-Cut Into New Locations:** Let ambient audio of the incoming scene (street bustle, engine hum, waves) fade in `0.15s–0.35s` cleanly without hard audio pops, and avoid starting VO on frame `0` of a cut (`caption_offset_in: 0.25–0.40s`).
   - **L-Cut Out of Emotional Lines:** Let the final `0.3s–0.6s` resonance of a scene's room tone and BGM swell bridge smoothly into the next visual establisher.
