# Automatic High-Production Documentary Scriptwriting & Production Blueprint Bible

This reference defines **Rule 2 (Mandatory Step 1)** for every future film (`film_01`, `film_02`, ...). Whenever the user initiates a new film with a topic, rough prompt, life event, or raw footage folder, agents MUST first execute a **Verified Place Research Pass** and then automatically draft **BOTH** broadcast-caliber deliverables BEFORE recording or editing begins:

1. **`film_XX/scripts/narration_script.md`** — Clean, teleprompter-ready, strictly English voiceover script with natural human breath/pause cues for recording.
2. **`film_XX/scripts/production_blueprint.md`** — Complete director's beat sheet containing the **Verified Place Research & Historical Context Dossier**, every act, Mode A (Verité), Mode B (Musical), Mode C (VO) segment, pacing targets, and **every planned editorial motion-graphics sequence + micro-SFX cue**.

---

## 1. Mandatory Step 1A — Verified Place Research Pass (Journalistic Substance)

Pure personal reflections alone can feel thin; pure encyclopedia facts alone feel like a dull school lecture. Real flagship documentaries (*Editorial Borders*, *editorial*, *Anthony Bourdain: Parts Unknown*, *editorial*) earn viewer respect by **teaching something genuine and unforgettable about the place while keeping a beating human heart at the center**.

Before writing a single sentence of narration, research the **real, verified context** of the exact neighborhoods, landmarks, transit systems, food traditions, and cities featured in the film:
- **History & Origin Stories:** What built this place, broke it, rebuilt it, or shaped its identity (urban planning policies, trade routes, historical turning points, migration, architecture, resilience)?
- **Hidden Mechanics & Contrasts:** What do tourists overlook that locals live every day? Why does a street, building, train system, or neighborhood look and work the way it does?
- **Cultural & Sensory Authenticity:** What makes this place unmistakably *itself* — its contradictions, rituals, sounds, light, pace, and unspoken social codes?
- **Fact Integrity Law:** Verify dates, names, numbers, and historical claims using live search / authoritative primary sources. **NEVER fabricate historical trivia, fake statistics, or vague hand-waving.** Log every verified fact & source inside `film_XX/scripts/production_blueprint.md`.

---

## 2. The Signature Formula: The 3-Layer Documentary Weave

Never dump history like a Wikipedia voiceover, and never float in disconnected diary thoughts. Every major scene should weave **ALL THREE LAYERS** cleanly:

### Layer 1 — Verified History & Context (*The Journalistic Spine*)
Reveal a crisp, surprising, verified truth about the place that immediately earns the viewer's curiosity and makes them smarter for watching.
- *Bad (Wikipedia Dump):* `"Founded in 1819, the city is an island state with a population of 5.9 million and a high GDP."`
- *Good (Journalistic Hook):* `"Sixty years ago, half of this island lived in overcrowded wooden slums with no running water. So the government made a radical bet that almost no other city on earth dared to try."`

### Layer 2 — Ground-Level Authenticity & Sensory Presence (*Standing There Right Now*)
Contrast the textbook/postcard story against how authentic the place *actually* feels on the street — the lived textures, smells, ambient sounds, imperfections, warmth, or tension right in front of your camera.
- *Good (Authentic Grounding):* `"Walk ten minutes away from the glass towers, and the glossy brochure disappears. Under the concrete blocks, plastic stools scrape across wet tile at seven in the morning, aunties argue over kopi, and the whole neighborhood runs at a human pulse."`

### Layer 3 — The "New Lens" Personal Reframing (*How Knowing Changes How You See & Feel*)
Turn the researched truth straight back into human perspective — explicitly showing how **knowing the history shifts the lens through which you see the place AND how it changes how you feel as a person**.
- *Good (The New Lens Turn):* `"Before I knew that story, these buildings just looked like neat rows of apartments. Now I can't walk under them without feeling a quiet ache — because once you see what a city looks like when it actually plans for ordinary people, you start asking harder questions about the place you call home."`

### Narrative Architecture & Delivery Voice
- **First-10-Seconds Cold Open Hook:** Open *in media res* on a concrete visual/auditory friction point or contradiction that plants an irresistible curiosity gap within 10 seconds.
- **Multi-Act Escalation:** Build 4–5 structured acts with escalating realizations, researched turns, sharp contrasts, and a closing thesis that reframes the opening question.
- **Late-Night Conversational Cadence ("Telling a Close Friend at 1 AM"):** First-person reflective honesty (`145–158 WPM` active spoken pace in natural `8–15` word thought chunks) — curious, observant, occasionally self-deprecating, humble enough to learn from a place, never preaching or performing fake trailer drama.

---

## 3. Substantial Live In-Camera Talk Integration (*Give Space to Real On-Camera Moments*)

A documentary feels infinitely more human and authentic when polished 1 AM retrospective studio VO breathes alongside **raw, unscripted in-the-moment on-camera talking**.

Whenever raw video clips already exist in `film_XX/raw_clips/` before scripting:
1. **Scan All Raw Speech Transcripts First (`inspect_footage.py`):** Never ignore clips where the filmmaker is speaking live to camera or reacting out loud in the moment.
2. **Apply the Personality & Substance Filter (Keep Heart, Humor & Living Memories — Cut Only Dead Filler):**
   - **GIVE SPACE TO (High-Priority Keep & Feature):**
     - **Playful Personality & Funny Lived Memories:** Being funny about the environment, goofing around, playful banter, laughing at yourself, quirky human moments — these are NOT filler; they are the real memory of the place and give the film an unforgettable human personality that makes the serious/historical beats hit twice as hard!
     - **Spontaneous Reactions & Vulnerability:** Honest in-the-moment awe, doubt, surprise, or candid feelings
     - **Ground-Level Observations:** Real comments about how the place *actually* feels, tastes, sounds, or contrasts with expectations
     - **Real Mini-Stories & Encounters:** Unexpected street moments or mid-walk reflections that feel electric *because* they weren't written at a desk
   - **CUT / SKIP (Do Not Force Into the Film):**
     - Purely dead logistical small talk (*"Testing mic"*, *"Okay guys we are walking left now"*) with zero humor, emotion, or personality
     - Unintelligible wind-ruined mumbling or repetitive dead-air rambling
3. **The "Setup → Step Back → Echo" Handoff Formula:**
   - **Setup:** Studio VO plants context or a question, then stops **`0.4s–0.8s` BEFORE** the live clip begins speaking.
   - **Step Back (`[LIVE IN-CAMERA TALK — ZERO VO]`):** Let the filmmaker talk naturally on camera with **ZERO studio VO over it**, **ZERO repeating/paraphrasing** what they're about to say, and music stripped bare or whisper-soft (`-22 dB`).
   - **Echo (`1.2s–2.5s`):** Let the natural room air linger for a beat after the live moment ends, then re-enter with retrospective VO or a researched historical turn that deepens what the viewer just witnessed.

```markdown
## Act 2 — <Scene Title>
<Studio VO sets up the emotional/historical tension, then steps back...>

[LIVE IN-CAMERA TALK — CLIP_042.mp4 (00:04.2–00:13.8) — ZERO VO]
*(Filmmaker speaking live on camera: "I honestly thought this street would feel like a tourist trap, but standing here at 7 AM...")*

[AMBIENT REACTION HOLD — 1.8s]
<Retrospective VO picks up cleanly without repeating a single word...>
```

---

## 4. Research-to-Motion-Graphics Synergy (Motion-First Script Conception)

Place research supercharges **Rule 4 (All-Out Editorial Motion Graphics)**! Never write narration separately from visuals — engineer bespoke motion moments directly from your researched facts:
- **Historical turning points & urban evolution** → **Animated `TimelineGraphic`** & **archival `PhotoBoard` / `DocumentHighlight`**
- **Trade routes, borders, colonial/urban maps, transit systems** → **Offline Natural Earth `FlightMap` / Geographic Zoom-In (`assets/maps/`)**
- **City vs. city, past vs. present, postcard vs. reality** → **`SplitComparison`** & **editorial `DataDiagram` / system schematic**
- **Iconic local figures, architecture, or street details** → **`rembg` `CutoutTextBehind` depth parallax** & **`ZoomLens` detail loupes**
- **Receipts, plaques, signs, articles, archival quotes** → **Layered `DocumentHighlight`** with warm amber multiply highlighter sweeps + synced paper/marker micro-SFX

Target **at least 1 bespoke editorial motion-graphics sequence every ~1.5–2.5 minutes** (minimum `4–8+` varied sequences across a full `10–16 min` documentary, never repeating the exact same graphic template back-to-back).

---

## 5. Strict Writing Bans (Instant Reject)

- **ZERO "See-Say" Narration:** Never describe literally what is already obvious on screen (*"Now I am walking down the street..."*, *"Here is a temple..."*).
- **ZERO Dry Textbook / Wikipedia Lecture Dumps:** Every historical fact MUST serve the story's emotional tension and connect back to lived authenticity and personal reframing.
- **ZERO Fabricated Facts:** Never invent dates, historical anecdotes, or statistics — verify everything in Step 1A.
- **ZERO Hollow Clichés & AI Slop:** Ban *"Welcome back to my channel"*, *"In today's fast-paced world"*, *"Little did I know"*, *"embarked on a journey"*, *"testament to"*, *"tapestry"*, *"rich history"*, *"vibrant culture"*, *"hidden gem"*, *"navigating the complexities"*, *"without further ado"*, *"buckle up"*, *"more than just a..."*.
- **ZERO Flat Chronological Traveloguing:** Ban *"First I woke up, then I took a train, then I ate lunch, then I went to the hotel."* Organize by **thematic curiosity, historical discovery, and personal transformation**.
- **100% Strictly English:** Clean natural English with exact proper-noun capitalization locked from Day 1 (captions will later be diff-checked word-for-word against `narration_script.md`).

---

## 6. Required File Schemas

### A. `film_XX/scripts/narration_script.md` (Teleprompter-Ready VO Master)
```markdown
# <Documentary Working Title>
- **Estimated Spoken Words:** ~1,400–1,800 words (target runtime ~12:00–16:00 with 35%–48% documentary breathing space)
- **Delivery Tone:** Journalistic curiosity × candid 1 AM personal reflection

---

## Cold Open — <Hook Beat Title>
[DIEGETIC ENTRY — 4.0s raw ambient sound, ZERO VO]

<Line 1 — concrete observation / friction hook within first 10 seconds.>
[BREATH — 0.8s]
<Line 2 — curiosity gap / central question.>

[MODE B MUSICAL SWELL — 6.0s, ZERO VO]

---

## Act 1 — <Act Title>
[MODE A VERITÉ — 8.0s living place scene, ZERO VO]

<Weave: Verified historical/cultural insight -> Ground-level authenticity -> New Lens personal reframing...>
[PAUSE — 1.5s]
[LIVE IN-CAMERA TALK — CLIP_018.mp4 (00:03.0–00:11.5) — ZERO VO]
[AMBIENT REACTION HOLD — 1.8s]
<Next beat picking up smoothly without repeating what was said on camera...>
```
*(Keep stage cues strictly inside `[SQUARE BRACKETS]` so `tools/validate_film_build.py`'s strict caption-lock parser strips cues cleanly and locks 100% of spoken words verbatim.)*

### B. `film_XX/scripts/production_blueprint.md` (Full Director's Beat Sheet & Research Dossier)
Must include ALL SEVEN sections:
1. **Verified Place Research & Historical Context Dossier:** Key verified dates, historical/cultural/urban facts, authenticity observations, sources checked, and the exact **"New Lens" Reframing** (how knowing this changes how we see the place and feel as a person).
2. **Curated Live In-Camera Talk Inventory:** Every substantial raw speaking clip selected (clip filename, in/out timestamps, verbatim transcript excerpt, why it earned screen time, and rejected filler notes).
3. **Core Premise, Central Question & Emotional Arc** (Cold Open → Acts 1–4 → Closing Thesis).
4. **3-Mode Breathing & Runtime Budget Table** targeting `~35%–48%` non-VO space (`Mode A Verité` incl. live talk + `Mode B Musical`) vs `~52%–65%` `Mode C VO + Editorial Motion Graphics`.
5. **Dynamic Pacing Plan** contrasting kinetic `0.8s–2.2s` sequences against earned `4.5s–7.5s` emotional holds.
6. **Master Editorial Motion-Graphics Roster** listing EVERY planned graphic across the film (Beat/Timestamp, Archetype, Researched Visual Concept & Assets, Synced Micro-SFX Cue).
7. **Act-by-Act Shot & Audio Direction Table** (Mode, Expected Location tag for Rule 10, Pacing cadence, Nat Sound / Ambience Bed, Live Talk Cue, Music Movement, VO Anchor, Historical/Authenticity Layer, Motion Graphic Cue).
