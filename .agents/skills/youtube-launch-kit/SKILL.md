---
name: youtube-launch-kit
description: >-
  Post-approval YouTube launch, thumbnail art-direction, and multi-platform teaser
  distribution sub-skill orchestrated by documentary-production. Trigger ONLY AFTER
  the user explicitly confirms the final edit is approved and ready to upload.
  Produces film_XX/launch_kit/: ranked YouTube titles, full description with exact
  timeline-derived chapters & verified music credits, SEO tags & hashtags, Behance/
  editorial cinema YouTube thumbnails (1280x720 + A/B variant + Two-Scale QC),
  3 distinct 9:16 teasers (History/Curiosity, Cinematic Emotion, Playful/Live
  Personality) + 1 dedicated YouTube Shorts "Related Video" bridge cut, and
  platform-native captions/hashtags for TikTok, Instagram Reels, and YouTube Shorts.
---

# YouTube Launch & Multi-Platform Distribution Kit (`youtube-launch-kit`)

Specialist **Post-Approval Launch & Distribution** sub-skill orchestrated by [`documentary-production`](../documentary-production/SKILL.md).

**STRICT TRIGGER GATE:** Activate **ONLY AFTER** the user explicitly confirms the final master edit is approved and ready to upload to YouTube. Never spend render time generating thumbnails or teasers for unapproved rough cuts.

**MANDATORY Pre-Execution Reading:**
- Read [references/launch_kit_spec.md](./references/launch_kit_spec.md) for exact formatting rules, vertical UI safe zones, thumbnail art-direction standards, and teaser construction recipes.
- Read the project's locked source-of-truth files (never guess or invent metadata!):
  1. `film_XX/project/timelines/final_edit_plan.json` (for exact `00:00` YouTube chapter timestamps, best visual shots, historical editorial explainers, and curated `live_talk: true` clips)
  2. `film_XX/scripts/narration_script.md` & `film_XX/scripts/production_blueprint.md` (for central curiosity hook, verified historical facts, and act titles)
  3. `film_XX/audio/music_credits.md` and `music/credits_and_licenses.md` (for 100% verified, accurate music credits — NEVER invent or hallucinate track credits!)
  4. The final approved master video in `film_XX/exports/`

---

## Complete Deliverable Package (`film_XX/launch_kit/`)

Generate ALL FOUR launch pillars cleanly inside `film_XX/launch_kit/`:

### 1. YouTube Upload Metadata (`film_XX/launch_kit/youtube_metadata.md`)
- **5 Ranked Title Options (`45–68` chars):** Distinct documentary angles (*Curiosity Gap*, *Historical Reveal*, *Personal Shift*, *Minimalist Cinema*, *Search-Friendly Hybrid*) — designed to **complement** the thumbnail text (never repeating the exact same words).
- **Complete Copy-Paste Description:**
  - Punchy 2-line hook above the *"Show more"* fold capturing both journalistic intrigue and personal heart
  - Brief human context paragraph
  - **Exact Timestamped YouTube Chapters** starting at `00:00` computed programmatically from `final_edit_plan.json` (minimum 3 chapters, every chapter `>= 10s`)
  - **Verified Music Credits** copied verbatim from `film_XX/audio/music_credits.md` / `music/credits_and_licenses.md`
- **YouTube Tags:** Copy-paste comma-separated SEO tag list (`<= 480` characters safely inside YouTube's 500-char limit).
- **YouTube Hashtags:** `3–5` clean, high-signal hashtags (`#PlaceName`, `#MiniDocumentary`, etc.).

### 2. Editorial Documentary YouTube Thumbnail (`film_XX/launch_kit/thumbnail/`)
Apply **Senior Art Director / Behance-grade restraint** (zero loud gaming-style neon strokes, zero shocked-face cutouts, zero glowing arrows, zero AI-slop stickers):
- **Primary (`thumbnail_1280x720.jpg` / `.png`, `1280×720`, `< 2 MB`):** Built from the film's single strongest already-graded hero frame (`assets/color/film_print_grade.py`), 1 dominant focal point, purposeful negative space, and crisp high-contrast editorial typography (`<= 3–4` words MAX) leaving the bottom-right `15%` clear for YouTube's duration timestamp badge.
- **Optional A/B Variant (`thumbnail_variant_b.jpg`):** Distinct visual concept (e.g., iconic place/architecture vs. human presence or archival editorial graphic hook) ready for YouTube Studio's **Test & Compare** feature.
- **Mandatory Two-Scale QC (`thumbnail_two_scale_qc.jpg`):** Composite and visually inspect via `read_file` at **mobile feed scale (`168px` wide)**, **desktop browse scale (`320px` wide)**, and **full `1280×720`** to prove instant readability and balanced visual hierarchy.

### 3. Four Vertical 9:16 Teasers (`film_XX/launch_kit/teasers/`, `1080×1920`, `24fps`, `-14.0 LUFS`)
All 3 core teasers work across **TikTok, Instagram Reels, AND staggered YouTube Shorts**, PLUS 1 dedicated YouTube-Shorts-native bridge cut:
1. **`teaser_01_curiosity_history_9x16.mp4` (`28–42s`) — The Historical Curiosity Hook:** Leads immediately with the sharpest verified historical/cultural twist + best editorial historical explainer animation cleanly reframed for 9:16 + real street payoff, ending on an irresistible curiosity gap.
2. **`teaser_02_cinema_emotion_9x16.mp4` (`25–38s`) — The Cinematic "New Lens" Mood Cut:** Leads with the film's most stunning warm negative film shots + tactile nat sound + a poignant 1 AM realization line + dynamic music swell (built for IG Reels saves & cinema-diary discovery).
3. **`teaser_03_personality_live_9x16.mp4` (`22–38s`) — The Playful / Live-Talk Personality Cut:** Showcases your best funny, candid, or playful live in-camera talking moment (`live_talk: true`) paired with authentic street energy — showing human warmth and living memory (huge comment driver on TikTok & IG).
4. **`teaser_04_yt_shorts_bridge_9x16.mp4` (`30–48s`) — Dedicated YouTube Shorts "Related Video" Bridge:** Tight mini-narrative arc ending on a clean curiosity cliffhanger + subtle visual/text cue pointing directly to YouTube Shorts' clickable **"Related Video"** link pill (keeping bottom-left and right-side YT Shorts UI zones 100% clear!).

**Mandatory Teaser Craft Standards:**
- **Smart 9:16 Reframing:** Subject-tracked vertical crop for filmed footage; clean archival matte-board framing or split-layout for wide `16:9` editorial motion graphics (NEVER awkwardly slicing off map labels or text!).
- **Subtitles:** Verified static **`Cormorant Garamond`** serif (`#F3EFE6`, sentence case, soft drop shadow ONLY — ZERO TikTok karaoke/neon/emoji slop!), positioned cleanly in the safe vertical band (`y = 62%–72%`) above platform captions and buttons.
- **Audio:** Smooth crossfades, preserved nat sound / clean live-talk mic, mastered to `-14.0 LUFS (±1.0)` & `<= -1.0 dBTP`.

### 4. Platform-Native Captions & Hashtags (`film_XX/launch_kit/social_captions.md`)
Write tailored copy for **EVERY** teaser across all three platforms:
- **TikTok:** Punchy 1–2 line conversational hook + curiosity loop + 4–6 targeted hashtags.
- **Instagram Reels:** Warm editorial micro-essay / diary caption + subtle *"Full documentary linked in bio"* cue + curated place/documentary hashtags.
- **YouTube Shorts:** Searchable Shorts title (`<= 60` chars) + crisp description pointing to the linked full video + 3–4 clean hashtags.
