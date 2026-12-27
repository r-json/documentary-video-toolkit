---
name: documentary-scriptwriting
description: >-
  Specialist documentary scriptwriter, researcher & showrunner sub-skill for Step 1
  (Rule 2) of every new film_XX project. Trigger automatically whenever starting a
  new film from a topic, rough prompt, life event, or raw footage folder to run a
  verified place-research pass (history, culture, architecture, hidden context) and
  draft BOTH film_XX/scripts/narration_script.md (teleprompter-ready journalistic ×
  1 AM personal retrospective VO weaving History -> Authenticity -> New Lens
  Reframing) and film_XX/scripts/production_blueprint.md (Verified Research Dossier
  + director's beat sheet mapping acts, 3-Mode breathing, dynamic ASL pacing, and
  all planned editorial motion-graphics sequences + micro-SFX cues).
---

# Documentary Scriptwriter & Researcher (`documentary-scriptwriting`)

Specialist **Rule 2 (Step 1)** sub-skill orchestrated by [`documentary-production`](../documentary-production/SKILL.md).

**MANDATORY Pre-Writing Reading:**
- Read [documentary_scriptwriting_guide.md](../documentary-production/references/documentary_scriptwriting_guide.md) before researching or drafting a single word.
- Cross-check [`docs/motion_capability_matrix.md`](../../../docs/motion_capability_matrix.md) so every researched historical/cultural beat unlocks real layered Editorial Motion Stack graphics.

---

## Execution Protocol (Mandatory Before Recording or Editing)

Whenever the user starts a new film (from a topic, rough notes, life event, Google Photos album, or `raw_clips/` folder):

1. **Inspect Available Footage & Curate Substantial Live In-Camera Talk First:**
   - If raw footage or a manifest (`film_XX/project/timelines/footage_manifest.json`) already exists, visually inspect keyframes AND **read EVERY raw-clip Whisper speech transcript** (`inspect_footage.py`).
   - **Apply the Personality & Substance Filter:** Whenever the filmmaker is talking or goofing around live on camera, preserve **human personality & living memories** while cutting only dead filler:
     - **KEEP & GIVE SPACE:** Funny moments in the environment, playful banter, doing goofy stuff that captures the real memory of the place, honest in-the-moment reactions, candid observations about authenticity, or unscripted mini story beats. Never over-sanitize personality out of the film!
     - **CUT / EXCLUDE:** Only dead logistical filler (*"Testing mic"*, *"Okay walking left now"*), wind-drowned mumbling, or empty rambling with zero humor, emotion, or insight.
   - Reserve explicit **`[LIVE IN-CAMERA TALK — <clip_id> (<in>–<out>) — ZERO VO]`** windows directly in `narration_script.md` and log a **Live In-Camera Talk Inventory** inside `production_blueprint.md` so studio VO hands off seamlessly without talking over or repeating live speech.
   - If starting from an idea/prompt pre-shoot, design the narrative arc, researched angles, and intentional live on-camera talk prompts/moments cleanly.
2. **Step 1A — Mandatory Verified Place Research Pass (Journalistic Substance):**
   - Actively research (via `search_web` / authoritative sources) the **real history, architecture, urban planning, culture, economics, and overlooked backstories** of the exact places featured in the film.
   - Verify all dates, names, figures, and historical facts — **NEVER invent trivia or rely on vague clichés (*"rich history"*, *"vibrant culture"*)**.
   - Identify **3–6 sharp, surprising, verified insights** that make viewers genuinely *learn* about the place AND directly transform how the filmmaker sees and feels standing there.
3. **Draft Deliverable 1 — `film_XX/scripts/narration_script.md`:**
   - **First-10-Seconds Cold Open Hook:** Start *in media res* on concrete sensory tension or an unexpected contradiction — zero greetings, zero throat-clearing.
   - **The 3-Layer Documentary Weave:** Continuously fuse:
     1. *Verified History & Context* (journalistic substance that makes the video genuinely educational and high-value)
     2. *Ground-Level Authenticity & Sensory Presence* (what the place honestly looks, sounds, and feels like on the street beyond the postcard)
     3. *The "New Lens" Personal Reframing* (how knowing that history changes how you see the place right in front of you — and how it shifts how you feel as a person)
   - **Teleprompter-Ready Format:** Strictly English, late-night conversational cadence (*"1 AM to a close friend"*), natural `8–15` word spoken phrasing, clear `[BREATH]`, `[PAUSE]`, `[MODE A VERITÉ]`, and `[MODE B MUSICAL]` cues strictly inside `[SQUARE BRACKETS]`.
   - **Strict Bans:** ZERO "see-say" narration, ZERO dry Wikipedia lecture dumps untethered from human feeling, ZERO AI clichés (*"tapestry"*, *"testament to"*, *"rich history"*, *"hidden gem"*, *"little did I know"*), ZERO flat chronological *"and then I went here"* recaps.
4. **Draft Deliverable 2 — `film_XX/scripts/production_blueprint.md`:**
   - **Verified Place Research & Historical Context Dossier** (facts, dates, sources, authenticity notes, and each beat's "New Lens" personal shift)
   - **3-Mode Breathing Architecture** (`mode_a_verite`, `mode_b_musical`, `mode_c_vo`, targeting `~35%–48%` non-VO living space)
   - **Dynamic ASL Pacing Plan** (`0.8s–2.2s` kinetic hooks/montages/motion explainers contrasted with `4.5s–7.5s` earned emotional holds)
   - **Look, Materials & Energy Arc** — one look preset (1-5) per film or act, named physical materials, ONE accent, the music arc (`curious > kinetic > intimate > silence > payoff`), and the exact lines that get silence before them. Give every spoken sentence one visual job.
   - **Master All-Out Editorial Motion-Graphics Roster** — turning researched history, geography, and contrast into varied code-rendered sequences across EVERY act (`FlightMap`, `TimelineGraphic`, `DocumentHighlight`, `PhotoBoard`, `CutoutTextBehind`, `SplitComparison`, `DataDiagram`, `BespokeChapterOpener`, `MatchCutBridge`) with synced micro-SFX cues (`±1 frame`)
   - **Expected Location Tags** per beat (preparing 100% Rule 10 location alignment from Day 1)
5. **Stop for Quick User Review (Before Recording/Editing):**
   - Present the researched historical angles, hook, act breakdown, and motion-graphics roster alongside both saved files so the user can refine personal feelings, lock the script, and record clean VO.
