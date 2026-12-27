# YouTube Launch Kit Specification — Metadata, Thumbnails & 9:16 Teasers

Concrete design, copywriting, reframing, and UI safe-zone standards for `.agents/skills/youtube-launch-kit/SKILL.md`.

---

## 1. YouTube Metadata Formula (`film_XX/launch_kit/youtube_metadata.md`)

### A. Title Architecture (5 Ranked Options, `45–68` Characters)
Never write generic diary titles (*"My Trip Vlog #2"*). Deliver 5 distinct options:
1. **Curiosity + History Hook:** *"Why [Place] Looks Nothing Like You Expect"* / *"The Hidden History Behind [Place]"*
2. **Personal "New Lens" Shift:** *"I Went to [Place] Expecting X. I Left Feeling Y."*
3. **Journalistic Contrast:** *"The Truth About [Place] Nobody Talks About"*
4. **Minimalist Cinema Essay:** *"[Evocative 3–5 Word Film Title] | [Place] Mini-Documentary"*
5. **Search-Friendly Hybrid:** Combines the exact destination keyword with a sharp human question.

**Title ↔ Thumbnail Synergy Law:** Never repeat the exact title text inside the thumbnail. The thumbnail delivers a **2–4 word visual punch or contrast**; the title delivers the **curiosity loop**.

### B. Exact Timestamped Chapters (`00:00`)
- Always compute chapter timestamps directly from `film_XX/project/timelines/final_edit_plan.json` (cumulative `dur_sec` / `tl_start` of each act/major beat).
- Must begin at `00:00`, contain at least `3` chapters, and keep every chapter `>= 10s` so YouTube natively renders interactive chapter markers.
- Name chapters evocatively (matching documentary acts, e.g., `00:00 Cold Open — ...`, `00:42 The History Nobody Tells You`, `04:18 On the Ground: ...`, `11:20 Seeing Home Through a New Lens`).

### C. Verified Music Credits (Zero Fabrication)
- Pull track names, artists, platforms, and license/attribution lines verbatim from `film_XX/audio/music_credits.md` and `music/credits_and_licenses.md`.
- If any credit entry is missing, flag it explicitly as `[VERIFY CREDIT BEFORE PUBLISHING]` rather than inventing an artist name.

### D. SEO Tags & Hashtags
- **Tags:** Single copy-paste comma-separated block, `<= 480` characters (YouTube hard cap is `500`), blending exact destination/landmarks, historical/cultural topics covered, documentary/cinematic film terms, and personal travel storytelling terms.
- **Hashtags:** `3–5` clean hashtags at the bottom of the description (avoid spammy 15-tag walls).

---

## 2. Editorial Documentary Thumbnail Art Direction (`1280×720`)

Governed by Senior Art Director principles (Behance/editorial documentary cinema — broadcast documentary quality):

1. **One Dominant Focal Point + Purposeful Negative Space:** Pick the single most arresting frame from the graded master (`assets/color/film_print_grade.py` look intact — zero neon oversaturation or artificial HDR glow). Give the eye clean breathing room for typography.
2. **Typography Restraint:**
   - Maximum **`2–4` short words** (or a single evocative word / year contrast like `1965 → NOW`).
   - Pair editorial serif (`Cormorant Garamond SemiBold` / `Libre Baskerville`) or crisp tracked grotesque sans-serif with clean alignment and purposeful scale — **ZERO thick comic outlines, neon bevels, glowing borders, or stock stickers**.
   - Subtle dark gradient scrim (`rgba(15, 13, 11, 0.45)`) behind text ONLY if needed for instant contrast.
3. **YouTube UI Safe Zones:**
   - Keep **bottom-right `15%` (`x > 1060, y > 600`)** completely clear of text and faces so YouTube's runtime pill (`14:22`) never blocks key elements.
   - Keep `5%` outer edge padding across all sides.
4. **Mandatory Two-Scale QC Sheet (`thumbnail_two_scale_qc.jpg`):**
   - Render a composite showing the thumbnail at:
     - **Mobile Feed Scale (`168×95`)** — verify instant focal read & zero unreadable micro-type
     - **Desktop Home Scale (`320×180`)** — verify hierarchy & color pop against both dark and light YouTube UI surfaces
     - **Full Resolution (`1280×720`)** — verify crisp edges, clean masking, and zero visual artifacts
   - Inspect visually with `read_file` before presenting to the user.

---

## 3. Vertical 9:16 Teaser Engineering (`1080×1920`, 24fps, `-14 LUFS`)

### Platform UI Safe Zones (`1080×1920`)
Protect every visual focal point and subtitle from TikTok, Instagram Reels, and YouTube Shorts overlays:
- **Top Safe Margin:** Keep `y < 180px` (`~9.5%`) clear of top nav/Following tabs.
- **Right Action Column:** Keep `x > 920px` (`~15%` right edge) clear of Like/Comment/Share buttons.
- **Bottom Caption & Related-Video Zone:** Keep `y > 1440px` (`~25%` bottom edge) clear of username, caption text, audio ticker, and YouTube Shorts' bottom-left **"Related Video"** pill.
- **Approved Vertical Subtitle Band:** Place verified `Cormorant Garamond` serif subtitles centered cleanly at **`y = 1220px–1380px`** (`MarginV ≈ 540–620` at `1920` height), `#F3EFE6`, sentence case, soft diffused drop shadow ONLY — zero karaoke word-pop boxes.

### Smart 16:9 → 9:16 Reframing Modes
Choose the right framing shot-by-shot (never blind center-crop everything):
1. **Full-Bleed Subject-Tracked 9:16 Crop:** For filmed human, street, architecture, and live-talk clips — center crop on the active subject/face (`crop=ih*9/16:ih:x_center`).
2. **Editorial Archival Card Frame (For Wide Editorial Maps / Timelines / Diagrams):** Mount the crisp `16:9` editorial motion graphic cleanly inside a warm charcoal archival frame (`#1A1714` with subtle `12fps` grain + thin warm-ivory hairline border) in the upper-middle safe zone (`y = 260..1180`), keeping every map label, timeline year, and highlighter sweep 100% legible without cropping off edges!

### The 4 Teaser Archetypes
| File | Runtime | Strategic Role | Target Platforms |
| :--- | :---: | :--- | :--- |
| `teaser_01_curiosity_history_9x16.mp4` | `28–42s` | **Journalistic Curiosity Hook:** Opens in the first `2s` with the sharpest verified historical twist + reframed editorial historical explainer + real street contrast → ends on an open curiosity loop. | TikTok, IG Reels, YT Shorts (Day 2–3) |
| `teaser_02_cinema_emotion_9x16.mp4` | `25–38s` | **Cinematic "New Lens" Mood Cut:** Visual-first warm negative film opening + tactile nat sound + most resonant 1 AM realization + emotional score swell. Built for high saves & shares. | IG Reels, TikTok, YT Shorts (Day 4–5) |
| `teaser_03_personality_live_9x16.mp4` | `22–38s` | **Playful / Live-Talk Personality Cut:** Features your funniest, most authentic in-camera talking/goofing-around moment (`live_talk: true`) + quick street contrast. Builds human warmth & comments. | TikTok, IG Reels, YT Shorts (Day 6–7) |
| `teaser_04_yt_shorts_bridge_9x16.mp4` | `30–48s` | **Dedicated YouTube Shorts Bridge:** Tight narrative setup + strongest visual payoff ending on a crisp cliffhanger pointing naturally to YouTube Shorts' native clickable **"Related Video"** link below. | YouTube Shorts (Launch Day!) |
