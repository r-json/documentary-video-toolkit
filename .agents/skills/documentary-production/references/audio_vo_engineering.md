# Audio Engineering, VO Cleanup & Broadcast Mastering Specification (Rules 5 & 7)

This reference defines the exact engineering standards for raw voiceover cleanup, post-assembly re-transcription verification, silky non-stop audio continuity, tactile micro-SFX, dynamic scoring, and EBU R128 broadcast mastering.

---

## 1. Raw Voiceover Cleanup & Mandatory Re-Transcription (Rule 5)

Whenever raw recorded voiceover audio is supplied alongside `film_XX/scripts/narration_script.md`:

1. **Word-Level Transcription & Alignment:**
   - Transcribe raw VO using `faster-whisper` (`large-v3` or best local model) or `whisperx` with **`condition_on_previous_text=False`** and **`vad_filter=False`** so false starts and repeated takes are NEVER hidden by Whisper decoding drift.
   - Align every spoken take line-by-line to `film_XX/scripts/narration_script.md`.
2. **Ruthless Take Selection:**
   - Delete **EVERY** stumble, misread, false start, stutter, repeated clause, filler sound, and weaker earlier retake.
   - Keep **ONLY the single cleanest, most natural, best-delivered take** per sentence.
3. **Surgical Polish & Natural Cadence:**
   - High-pass filter (`~80 Hz`), gentle de-click / de-plosive / noise reduction without hollow/robotic artifacts, warm intimate vocal presence EQ, gentle compression (`~2.5:1–3:1`).
   - Bridge every splice with **`25ms–60ms` cosine micro-crossfades** and extracted **clean room tone** so edits are 100% invisible while preserving natural human breaths and late-night pacing.
4. **MANDATORY Post-Assembly Re-Transcription Proof (`0` Retakes Guaranteed):**
   - Export standalone **`film_XX/audio/vo_master.wav`**.
   - **Re-transcribe `vo_master.wav` itself** into **`film_XX/project/timelines/vo_master_transcript.json`** (`condition_on_previous_text=False`, `vad_filter=False`).
   - Run `tools/validate_film_build.py` to programmatically prove:
     - `repeated_sentence_count == 0`
     - `false_start_count == 0`
     - `duplicate_4gram_count == 0` (back-to-back or within 15s, excluding script-intentional refrains)
   - Write **`film_XX/project/qc/vo_cleanup_audit.md`** listing every deleted retake/mistake with its original raw timestamp and reason.

---

## 2. Silky Film-Grade Audio Mixing (Zero Hard Cuts, Zero Audio Dropouts)

Every film master MUST sound seamless from frame 1 to fade-out:

1. **Per-Clip Nat-Sound Cleanup:**
   - Apply **`80–100 Hz` high-pass filter** (`highpass=f=85`) + gentle spectral denoise (**`afftdn`** tuned cleanly so zero metallic/watery artifacts appear) to raw camera mic audio before mixing.
   - NEVER globally mute raw clips — real ambient sound grounds the film in physical reality.
2. **Continuous Seamless Scene Ambience Beds:**
   - Extract or layer a **continuous ambient room-tone / environment bed** spanning the ENTIRE duration of each scene (airport terminal hum, rain on glass, quiet street air, conference murmur, night crickets).
   - Because this bed runs uninterrupted underneath picture cuts, the noise floor **NEVER drops to digital zero or jumps abruptly** when shots change.
3. **Mandatory Constant-Power Crossfades & J/L-Cuts:**
   - Apply **`300ms–750ms` constant-power crossfades** (`qsin` / `tri`) across **EVERY** clip audio boundary (**zero 0ms raw-audio hard cuts**).
   - Apply **`0.5s–1.8s` J-cuts and L-cuts** across scene transitions so incoming atmosphere pre-laps cleanly and outgoing room tone trails naturally.
4. **Rich Tactile Micro-SFX Synced to Every Motion Graphic & Editorial Beat:**
   - Sync subtle, low-passed, organic micro-SFX (`-22 dB` to `-15 dB`) within **`±1 frame` (`±42ms` @ 24fps)** of visual peaks:
     - Documents/emails/boards → soft archival paper slide, cardstock settle, felt-marker highlighter swipe
     - Photo boards / film strips / cutouts → crisp muted 35mm camera shutter, print toss, soft air shift
     - Maps / timelines / diagrams → understated cartographic tick, subtle graphite/ink brush, soft air/whoosh swell
5. **Substantial Live In-Camera Talk Protection (`has_dialogue: true` / `live_talk: true`):**
   - Whenever the filmmaker speaks live on camera in a curated substantial clip, **NEVER mute the clip** and **NEVER overlap studio `vo_master.wav`** across that window.
   - Clean the live mic track (`80–100 Hz` HPF + gentle `afftdn` + subtle vocal presence/leveling so loudness bridges smoothly with `vo_master.wav` while preserving real on-location air).
   - Strip music to bare air/silence (or whisper-soft `~-22 dB` bed) and bridge cleanly with `0.4s–0.8s` VO pre-clearance before live speech and `1.2s–2.5s` ambient reaction tail afterward.
6. **Dynamic Multi-Movement Documentary Score (Never Flat Elevator Music):**
   - Full law, measurements and cue-sheet format: [dynamic_music_architecture.md](./dynamic_music_architecture.md). Build stems with `tools/build_score.py`; every cue change has a written bridge.
   - Score with distinct emotional movements across acts (tension → curiosity → momentum → quiet intimacy → emotional swell → gentle resolution).
   - Duck smoothly under VO (`~-18 dB` to `-22 dB` relative to VO), **strip completely to silence or bare air** during `mode_a_verite` scenes and before vulnerable thesis lines, and swell cleanly during `mode_b_musical` sequences.

---

## 3. Broadcast Loudness Master Spec (EBU R128 / YouTube Cinema Target)

1. **Two-Pass `loudnorm` Mastering:**
   - Pass 1: Measure full mixed WAV with `loudnorm=I=-14.0:TP=-1.8:LRA=11:print_format=json`.
   - Pass 2: Apply linear `loudnorm` with measured `measured_I`, `measured_LRA`, `measured_TP`, `measured_thresh`, `offset` targeting **`I=-14.0 LUFS`**, **`TP=-1.8 dBTP`** (leaves safe `0.8 dB` headroom so AAC encoding never overshoots `-1.0 dBTP`), **`LRA=11`**.
2. **Final Verification Gate (`tools/validate_film_build.py`):**
   - Integrated Loudness: **`-14.0 LUFS (±1.0)`** (`-15.0` to `-13.0 LUFS`).
   - True Peak Ceiling: **`<= -1.0 dBTP`** (zero clipping).
   - Audio Seam Discontinuity Check: **`0` sample clicks** and **`0` abrupt noise-floor jumps** across cut boundaries.
