#!/usr/bin/env python3
"""
render_docu.py — Production Cinema Renderer & Broadcast Audio Mixer
for the Cinematic Editorial Documentary Film Pipeline.

Capabilities:
- Mandatory pre-render validation gate via `tools/validate_film_build.py`
  (blocks rendering on clip recycling, banned AI-slop overlays, crude zoompan,
  missing/fallback subtitle fonts, script caption drift, or loudness violations).
- Mixed-camera/phone normalization to 1920x1080 (16:9) or 1080x1920 (9:16),
  24fps, yuv420p, SAR 1:1, 48kHz stereo audio (auto-injects silent audio if missing).
- Canonical Color Grading Pipeline (`assets/color/film_print_grade.py` ->
  `build_film_print_grade` + `assets/color/warm_negative_film.cube`).
- Dynamic Audio Mixing:
  - Click-free audio fade-in/fade-out on every segment cut.
  - Sample-accurate smooth music ducking (~12–15% during VO/live dialogue)
    and music swells (~35–45% during silent cinema holds).
  - Final broadcast loudness mastering (`loudnorm=I=-14:TP=-1.0:LRA=11`) verified
    against `-14.0 LUFS (±1.0)` and `<= -1.0 dBTP`.
- Verified cinema serif subtitles (`Cormorant Garamond` / `EB Garamond` /
  `Libre Baskerville` loaded explicitly via `fontsdir=` from `film_XX/project/fonts/`
  or `assets/fonts/` — ZERO silent sans-serif fallbacks).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import textwrap
import wave
from array import array
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[4]
if str(_REPO_ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "tools"))
if str(_REPO_ROOT / "assets" / "color") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "assets" / "color"))

import validate_film_build as film_validator  # noqa: E402
from film_print_grade import build_film_print_grade  # noqa: E402

REQUIRED_ACTS_ORDER = ["cold_open", "intro", "build_up", "climax", "outro"]
MUSIC_EXTENSIONS = {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".opus"}

BANNED_CRINGE_PHRASES = [
    "welcome to my channel",
    "welcome back to my channel",
    "what's up guys",
    "whats up guys",
    "don't forget to like and subscribe",
    "in today's fast-paced world",
    "in todays fast-paced world",
    "little did i know",
    "sa paglalakbay ng buhay",
    "samahan niyo ako",
    "join me as we explore",
    "buckle up",
    "without further ado",
]

COLOR_PRESETS: dict[str, str] = {
    # Canonical color grading pipeline (assets/color/film_print_grade.py + warm_negative_film.cube)
    "grade_gold_200": "grade_canonical",
    "none": "null",
}


def find_project_root() -> Path:
    cwd = Path.cwd().resolve()
    script_root = Path(__file__).resolve().parents[4]
    if (cwd / "work").exists() or (cwd / ".agents").exists():
        return cwd
    if (script_root / "work").exists() or (script_root / ".agents").exists():
        return script_root
    return cwd


def escape_ffmpeg_filter_path(path: Path | str, base_dir: Path | None = None) -> str:
    r"""
    Escape a file path for safe embedding inside an FFmpeg filter option
    (e.g. subtitles=filename='...' or lut3d=file='...') across Windows, macOS, and Linux.

    1. Uses a clean relative path when inside base_dir (avoids Windows C: drive colons entirely).
    2. Normalizes Windows backslashes to forward slashes (supported natively by Windows CRT/libass).
    3. Escapes \, ', :, [, ], ,, ; according to FFmpeg avfilter unescaping rules.
    """
    p = Path(path)
    if base_dir is not None:
        try:
            p = p.resolve().relative_to(base_dir.resolve())
        except ValueError:
            p = p.resolve()

    posix_str = str(p).replace("\\", "/")
    # Escape characters significant to FFmpeg filtergraph & option parser inside single quotes
    escaped = (
        posix_str.replace("'", r"\'")
        .replace(":", r"\:")
        .replace("[", r"\[")
        .replace("]", r"\]")
        .replace(",", r"\,")
        .replace(";", r"\;")
    )
    return f"'{escaped}'"


def probe_clip_info(file_path: Path) -> dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(file_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {file_path}: {proc.stderr.strip()}")
    data = json.loads(proc.stdout or "{}")
    streams = data.get("streams") or []
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if v_stream is None:
        raise RuntimeError(f"No video stream in {file_path}")

    duration = 0.0
    for cand in (v_stream.get("duration"), (data.get("format") or {}).get("duration")):
        if cand is not None:
            try:
                duration = float(cand)
                if duration > 0:
                    break
            except (ValueError, TypeError):
                pass
    return {
        "duration_sec": duration,
        "has_audio": a_stream is not None,
    }


def format_srt_timestamp(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def format_timecode_mmss(seconds: float) -> str:
    seconds = max(0.0, seconds)
    mins = int(seconds // 60)
    secs = seconds - mins * 60
    return f"{mins:02d}:{secs:04.1f}"


def wrap_cinema_caption(text: str, max_chars: int = 42) -> str:
    clean = re.sub(r"\s+", " ", text.strip())
    if len(clean) <= max_chars:
        return clean
    lines = textwrap.wrap(clean, width=max_chars, break_long_words=False, break_on_hyphens=False)
    if len(lines) <= 2:
        # Balance two lines aesthetically
        words = clean.split(" ")
        if len(words) >= 4:
            mid = len(clean) / 2.0
            best_idx = 1
            best_diff = float("inf")
            acc = 0
            for i in range(1, len(words)):
                acc += len(words[i - 1]) + (1 if i > 1 else 0)
                diff = abs(acc - mid)
                if diff < best_diff:
                    best_diff = diff
                    best_idx = i
            l1 = " ".join(words[:best_idx])
            l2 = " ".join(words[best_idx:])
            if len(l1) <= max_chars + 4 and len(l2) <= max_chars + 4:
                return f"{l1}\n{l2}"
        return "\n".join(lines)
    return "\n".join(lines[:2])


def validate_edit_plan(
    plan: dict[str, Any],
    root: Path,
    strict_bounds: bool = True,
    allow_partial_acts: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any], list[str], list[str]]:
    """
    Validate edit_plan.json against the Phase 3 Director's Audit rules.
    Returns (timeline_segments, metrics, warnings, errors).
    """
    warnings: list[str] = []
    errors: list[str] = []

    segments = plan.get("segments")
    if not isinstance(segments, list) or not segments:
        errors.append("edit_plan.json must contain a non-empty 'segments' list.")
        return [], {}, warnings, errors

    probe_cache: dict[str, dict[str, Any]] = {}
    timeline: list[dict[str, Any]] = []
    cursor = 0.0
    acts_seen: list[str] = []

    breathing_sec = 0.0
    vo_beats = 0
    editorial_graphics_sec = 0.0
    chapter_cards_count = 0
    location_stamps_count = 0
    callouts_count = 0
    push_ins_count = 0

    for idx, seg in enumerate(segments, start=1):
        seg_id = str(seg.get("id") or f"seg_{idx:02d}")
        act = str(seg.get("act") or "").strip().lower()
        if act:
            if act not in acts_seen:
                acts_seen.append(act)
        else:
            warnings.append(f"[{seg_id}] Missing 'act' label.")

        src_rel = seg.get("source")
        if not src_rel:
            errors.append(f"[{seg_id}] Missing 'source' clip path.")
            continue

        src_path = (root / src_rel).resolve() if not Path(src_rel).is_absolute() else Path(src_rel).resolve()
        if not src_path.exists():
            errors.append(f"[{seg_id}] Source file does not exist: {src_rel}")
            continue

        key = str(src_path)
        if key not in probe_cache:
            try:
                probe_cache[key] = probe_clip_info(src_path)
            except Exception as exc:
                errors.append(f"[{seg_id}] Cannot read source clip {src_rel}: {exc}")
                continue
        clip_info = probe_cache[key]

        try:
            in_sec = float(seg.get("in_sec", 0.0))
            out_sec = float(seg.get("out_sec", clip_info["duration_sec"]))
        except (TypeError, ValueError):
            errors.append(f"[{seg_id}] Invalid in_sec/out_sec values.")
            continue

        dur = round(out_sec - in_sec, 3)
        if in_sec < -0.01 or dur < 0.35:
            errors.append(f"[{seg_id}] Invalid trim window ({in_sec:.2f}s -> {out_sec:.2f}s, dur={dur:.2f}s < 0.35s).")
            continue

        if clip_info["duration_sec"] > 0 and out_sec > clip_info["duration_sec"] + 0.15:
            errors.append(
                f"[{seg_id}] out_sec ({out_sec:.2f}s) exceeds source clip duration ({clip_info['duration_sec']:.2f}s)."
            )
            continue
        out_sec = min(out_sec, clip_info["duration_sec"]) if clip_info["duration_sec"] > 0 else out_sec
        dur = round(out_sec - in_sec, 3)

        vo_caption = str(seg.get("vo_caption") or "").strip()
        has_dialogue = bool(seg.get("has_dialogue", False))
        breathing_room = bool(seg.get("breathing_room", False))

        # Rule 4: HARD BAN on AI-Slop Overlays & Robotic 1.07x Zoom Spam
        for banned_field in ("chapter_card", "location_stamp", "callout_text"):
            val = seg.get(banned_field)
            if val not in (None, False, "", {}, []):
                errors.append(
                    f"[{seg_id}] BANNED AI-SLOP OVERLAY: '{banned_field}' is strictly prohibited. "
                    f"Use real broadcast editorial tactile editorial motion sequences instead."
                )

        motion_raw = str(seg.get("motion") or "").strip().lower()
        if motion_raw in ("slow_push_in", "zoom_spam", "1.07x_zoom"):
            errors.append(
                f"[{seg_id}] BANNED ZOOM SPAM: Robotic '{motion_raw}' (1.07x zoom spam) is strictly prohibited."
            )

        # Rule 1: Dialogue Protection Test
        if has_dialogue and vo_caption:
            errors.append(
                f"[{seg_id}] DIALOGUE PROTECTION VIOLATION: Segment has 'has_dialogue: true' "
                f"AND a VO caption ('{vo_caption}'). Never place VO captions over real human dialogue."
            )

        # Rule 2: Breathing Room Integrity
        if breathing_room and vo_caption:
            errors.append(
                f"[{seg_id}] BREATHING ROOM VIOLATION: Segment is marked 'breathing_room: true' "
                f"but contains vo_caption ('{vo_caption}'). Breathing room segments must have ZERO VO."
            )

        # Rule 4: Anti-Cringe & Word Economy Check
        if vo_caption:
            vo_beats += 1
            lower_vo = vo_caption.lower()
            for phrase in BANNED_CRINGE_PHRASES:
                if phrase in lower_vo:
                    errors.append(
                        f"[{seg_id}] ANTI-CRINGE VIOLATION: Banned cliché '{phrase}' detected in '{vo_caption}'."
                    )
            words = re.findall(r"\S+", vo_caption)
            if len(words) > 16:
                warnings.append(
                    f"[{seg_id}] VO beat has {len(words)} words (target max 8–14 words): '{vo_caption}'"
                )

        if breathing_room and not vo_caption:
            breathing_sec += dur

        seg_entry = {
            **seg,
            "id": seg_id,
            "act": act or "build_up",
            "source_path": src_path,
            "source_rel": src_rel,
            "source_has_audio": clip_info["has_audio"],
            "in_sec": round(in_sec, 3),
            "out_sec": round(out_sec, 3),
            "duration_sec": dur,
            "timeline_start": round(cursor, 3),
            "timeline_end": round(cursor + dur, 3),
            "vo_caption": vo_caption,
            "has_dialogue": has_dialogue,
            "breathing_room": breathing_room,
        }
        cursor = seg_entry["timeline_end"]
        timeline.append(seg_entry)

    total_runtime = round(cursor, 3)
    breathing_ratio = (breathing_sec / total_runtime) if total_runtime > 0 else 0.0
    breathing_pct = round(breathing_ratio * 100.0, 1)
    editorial_graphics_pct = round((editorial_graphics_sec / total_runtime) * 100.0, 1) if total_runtime > 0 else 0.0

    if not allow_partial_acts:
        missing_acts = [a for a in REQUIRED_ACTS_ORDER if a not in acts_seen]
        if missing_acts:
            warnings.append(
                f"Missing standard 5-act section(s): {', '.join(missing_acts)}. "
                f"(Expected: {', '.join(REQUIRED_ACTS_ORDER)})"
            )

    if total_runtime > 0:
        if breathing_ratio < 0.35 or breathing_ratio > 0.45:
            msg = (
                f"BREATHING ROOM RATIO ({breathing_pct:.1f}%) is outside the mandatory 35.0%–45.0% target "
                f"({breathing_sec:.1f}s / {total_runtime:.1f}s)."
            )
            if strict_bounds:
                errors.append(msg)
            else:
                warnings.append(msg)
        if editorial_graphics_pct > 15.5:
            warnings.append(
                f"EDITORIAL RESTRAINT WARNING: Editorial graphics occupy {editorial_graphics_pct:.1f}% of runtime "
                f"({editorial_graphics_sec:.1f}s / {total_runtime:.1f}s) — keep within 10%–15% max."
            )

    metrics = {
        "segment_count": len(timeline),
        "total_runtime_sec": total_runtime,
        "breathing_room_sec": round(breathing_sec, 2),
        "breathing_room_pct": breathing_pct,
        "vo_beats_count": vo_beats,
        "acts_present": acts_seen,
        "editorial_graphics_sec": round(editorial_graphics_sec, 2),
        "editorial_graphics_pct": editorial_graphics_pct,
        "chapter_cards_count": chapter_cards_count,
        "location_stamps_count": location_stamps_count,
        "callouts_count": callouts_count,
        "push_ins_count": push_ins_count,
    }
    return timeline, metrics, warnings, errors


def build_video_norm_filter(width: int, height: int, fps: int, fit_mode: str) -> str:
    if fit_mode == "cover":
        scale_pad = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={width}:{height}"
        )
    elif fit_mode == "blur_bg":
        return (
            f"split[bg][fg];"
            f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"boxblur=24:4[bgb];"
            f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos[fgs];"
            f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2,fps={fps},setsar=1,format=yuv420p"
        )
    else:
        # Default 'contain': zero head-chopping, clean cinema letterbox/pillarbox if aspect differs
        scale_pad = (
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black"
        )
    return f"{scale_pad},fps={fps},setsar=1,format=yuv420p"


def render_normalized_segments(
    timeline: list[dict[str, Any]],
    cache_dir: Path,
    root: Path,
    width: int,
    height: int,
    fps: int,
    default_fit_mode: str,
    force: bool = False,
) -> list[Path]:
    """
    Stage 1: Trim and normalize each segment into an identical mezzanine format
    (width x height, 24fps, yuv420p, 48kHz stereo PCM with smooth fade-in/fade-out
    and optional tactile editorial micro-SFX).
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    rendered_paths: list[Path] = []

    for idx, seg in enumerate(timeline, start=1):
        dur = seg["duration_sec"]
        fit_mode = str(seg.get("fit_mode") or default_fit_mode).lower()
        nat_vol = float(seg.get("nat_volume", 0.90 if not seg["vo_caption"] else 0.70))
        if seg.get("mute_source_audio", False):
            nat_vol = 0.0

        fade_in = min(float(seg.get("audio_fade_in", 0.12)), dur / 3.0)
        fade_out = min(float(seg.get("audio_fade_out", 0.12)), dur / 3.0)
        fade_out_start = max(0.0, dur - fade_out)

        sfx_cfg = seg.get("sfx")
        sfx_path: Path | None = None
        if isinstance(sfx_cfg, str) and sfx_cfg.strip():
            cand_sfx = (root / sfx_cfg).resolve() if not Path(sfx_cfg).is_absolute() else Path(sfx_cfg).resolve()
            if cand_sfx.exists():
                sfx_path = cand_sfx

        sig_payload = json.dumps(
            {
                "src": str(seg["source_path"]),
                "mtime": seg["source_path"].stat().st_mtime_ns,
                "in": seg["in_sec"],
                "dur": dur,
                "w": width,
                "h": height,
                "fps": fps,
                "fit": fit_mode,
                "vol": nat_vol,
                "fi": round(fade_in, 4),
                "fo": round(fade_out, 4),
                "sfx": str(sfx_path) if sfx_path else None,
            },
            sort_keys=True,
        )
        sig = hashlib.sha1(sig_payload.encode("utf-8")).hexdigest()[:12]
        out_seg = cache_dir / f"seg_{idx:03d}_{seg['id']}_{sig}.nut"

        if not force and out_seg.exists() and out_seg.stat().st_size > 0:
            print(f"  [stage 1] [{idx}/{len(timeline)}] Cached segment {seg['id']} ({dur:.2f}s)", flush=True)
            rendered_paths.append(out_seg)
            continue

        print(
            f"  [stage 1] [{idx}/{len(timeline)}] Normalizing {seg['id']} | "
            f"{seg['source_rel']} [{seg['in_sec']:.2f}s -> {seg['out_sec']:.2f}s]",
            flush=True,
        )

        # Build FFmpeg inputs & filtergraph dynamically
        cmd: list[str] = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            f"{seg['in_sec']:.3f}",
            "-t",
            f"{dur:.3f}",
            "-i",
            str(seg["source_path"]),
        ]
        next_input_idx = 1

        use_silent_input = not (seg["source_has_audio"] and nat_vol > 0.0)
        silent_input_idx: int | None = None
        if use_silent_input:
            cmd.extend(["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"])
            silent_input_idx = next_input_idx
            next_input_idx += 1

        sfx_input_idx: int | None = None
        if sfx_path is not None:
            cmd.extend(["-i", str(sfx_path)])
            sfx_input_idx = next_input_idx
            next_input_idx += 1

        # Video filter chain
        vf_parts: list[str] = []
        vf_norm = build_video_norm_filter(width, height, fps, fit_mode)
        vf_parts.append(f"[0:v:0]{vf_norm},format=yuv420p[v]")

        # Audio filter chain (natural clip audio + optional tactile editorial micro-SFX)
        if not use_silent_input:
            af_base = (
                f"[0:a:0]aresample=48000,aformat=sample_fmts=s16:sample_rates=48000:channel_layouts=stereo,"
                f"volume={nat_vol:.4f},"
                f"afade=t=in:st=0:d={fade_in:.4f},"
                f"afade=t=out:st={fade_out_start:.4f}:d={fade_out:.4f}"
            )
        else:
            af_base = f"[{silent_input_idx}:a:0]aformat=sample_fmts=s16:sample_rates=48000:channel_layouts=stereo"

        if sfx_input_idx is not None:
            delay_ms = max(0, int(round(float(seg.get("sfx_delay_sec", 0.0)) * 1000)))
            sfx_vol = float(seg.get("sfx_volume", 0.10))
            vf_parts.append(f"{af_base}[abase]")
            vf_parts.append(
                f"[{sfx_input_idx}:a:0]aresample=48000,"
                f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                f"lowpass=f=3200,atrim=0:0.45,asetpts=PTS-STARTPTS,"
                f"afade=t=in:st=0:d=0.02,afade=t=out:st=0.20:d=0.25,"
                f"volume={sfx_vol:.4f},adelay={delay_ms}|{delay_ms},"
                f"apad=whole_dur={dur:.3f}[asfx]"
            )
            vf_parts.append(
                "[abase][asfx]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                "aformat=sample_fmts=s16:sample_rates=48000:channel_layouts=stereo[a]"
            )
        else:
            vf_parts.append(f"{af_base}[a]")

        cmd.extend(
            [
                "-filter_complex",
                ";".join(vf_parts),
                "-map",
                "[v]",
                "-map",
                "[a]",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(fps),
                "-c:a",
                "pcm_s16le",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-shortest",
                "-y",
                str(out_seg),
            ]
        )

        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"Failed normalizing segment {seg['id']}: {proc.stderr.strip()}")
        rendered_paths.append(out_seg)

    return rendered_paths


def discover_music_tracks(plan: dict[str, Any], root: Path) -> list[Path]:
    music_cfg = plan.get("music") or {}
    if music_cfg.get("enabled") is False:
        return []

    explicit_tracks: list[str] = []
    if isinstance(music_cfg.get("tracks"), list):
        explicit_tracks.extend(str(t) for t in music_cfg["tracks"] if t)
    elif music_cfg.get("track"):
        explicit_tracks.append(str(music_cfg["track"]))

    resolved: list[Path] = []
    for tr in explicit_tracks:
        p = (root / tr).resolve() if not Path(tr).is_absolute() else Path(tr).resolve()
        if p.exists() and p.is_file():
            resolved.append(p)

    if resolved:
        return resolved

    # Backwards-compatible top-level music_path
    top_music_path = plan.get("music_path")
    if top_music_path:
        p = (root / str(top_music_path)).resolve() if not Path(str(top_music_path)).is_absolute() else Path(str(top_music_path)).resolve()
        if p.exists() and p.is_file():
            return [p]

    music_dir = root / "music"
    if not music_dir.exists():
        return []
    auto_tracks = sorted(
        [
            p
            for p in music_dir.iterdir()
            if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in MUSIC_EXTENSIONS
        ],
        key=lambda p: p.name.lower(),
    )
    if auto_tracks:
        return auto_tracks

    # Also support act-bucketed BGM folders (01_cold_open_tension .. 04_warm_outro), excluding 05_sfx_textures
    bucket_tracks: list[Path] = []
    for sub in sorted(music_dir.iterdir(), key=lambda p: p.name.lower()):
        if sub.is_dir() and "sfx" not in sub.name.lower() and not sub.name.startswith("."):
            sub_files = sorted(
                [p for p in sub.iterdir() if p.is_file() and p.suffix.lower() in MUSIC_EXTENSIONS],
                key=lambda p: p.name.lower(),
            )
            if sub_files:
                bucket_tracks.append(sub_files[0])
    return bucket_tracks


def build_volume_envelope(
    timeline: list[dict[str, Any]],
    total_runtime_sec: float,
    music_cfg: dict[str, Any],
    ctrl_hz: int = 100,
) -> tuple[list[float], int]:
    """Build a 100Hz smoothed dynamic duck/swell envelope for the full documentary timeline."""
    duck_vol = float(music_cfg.get("duck_volume", 0.13))
    swell_vol = float(music_cfg.get("swell_volume", 0.40))
    neutral_vol = float(music_cfg.get("neutral_volume", round((duck_vol + swell_vol) * 0.45, 3)))
    master_fade_in = max(0.1, float(music_cfg.get("fade_in", 1.8)))
    master_fade_out = max(0.2, float(music_cfg.get("fade_out", 3.5)))

    n_ctrl = max(2, int(math.ceil(total_runtime_sec * ctrl_hz)) + 1)
    env = [neutral_vol] * n_ctrl

    for seg in timeline:
        s_idx = max(0, int(round(seg["timeline_start"] * ctrl_hz)))
        e_idx = min(n_ctrl, int(round(seg["timeline_end"] * ctrl_hz)))
        if seg["breathing_room"] and not seg["has_dialogue"] and not seg["vo_caption"]:
            target = swell_vol
        elif seg["has_dialogue"] or seg["vo_caption"]:
            target = duck_vol
        else:
            target = neutral_vol
        for i in range(s_idx, e_idx):
            env[i] = target

    pad_steps = int(round(0.35 * ctrl_hz))
    ducks = [i for i, v in enumerate(env) if v <= duck_vol + 1e-4]
    for i in ducks:
        lo = max(0, i - pad_steps)
        hi = min(n_ctrl, i + pad_steps + 1)
        for j in range(lo, hi):
            if env[j] > duck_vol:
                env[j] = duck_vol

    win_len = max(3, int(round(0.85 * ctrl_hz)))
    if win_len % 2 == 0:
        win_len += 1
    half = win_len // 2
    kernel = [0.5 * (1.0 - math.cos(2.0 * math.pi * k / (win_len - 1))) for k in range(win_len)]
    k_sum = sum(kernel) or 1.0
    kernel = [k / k_sum for k in kernel]

    smoothed: list[float] = [0.0] * n_ctrl
    for i in range(n_ctrl):
        acc = 0.0
        for k_i, w in enumerate(kernel):
            src_i = min(n_ctrl - 1, max(0, i + k_i - half))
            acc += env[src_i] * w
        smoothed[i] = acc

    fi_steps = max(1, int(round(master_fade_in * ctrl_hz)))
    fo_steps = max(1, int(round(master_fade_out * ctrl_hz)))
    for i in range(min(fi_steps, n_ctrl)):
        t_norm = i / fi_steps
        smoothed[i] *= 0.5 * (1.0 - math.cos(math.pi * t_norm))
    for i in range(min(fo_steps, n_ctrl)):
        idx_end = n_ctrl - 1 - i
        if idx_end >= 0:
            t_norm = i / fo_steps
            smoothed[idx_end] *= 0.5 * (1.0 - math.cos(math.pi * t_norm))

    return smoothed, n_ctrl


def _decode_audio_to_wav(src: Path, dest: Path, sr: int = 48000, start_offset: float = 0.0) -> bool:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        f"{start_offset:.3f}" if start_offset > 0 else "0",
        "-i",
        str(src),
        "-vn",
        "-ac",
        "2",
        "-ar",
        str(sr),
        "-c:a",
        "pcm_s16le",
        "-y",
        str(dest),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode == 0 and dest.exists() and dest.stat().st_size > 44


def build_multitrack_music_bed(
    music_cues: list[dict[str, Any]],
    timeline: list[dict[str, Any]],
    total_runtime_sec: float,
    music_cfg: dict[str, Any],
    root: Path,
    work_dir: Path,
) -> Path | None:
    """
    Build a sample-accurate 48kHz stereo WAV music bed from per-Act `music_cues`:
    - Assigns a distinct BGM track per Act (e.g. cold_open, intro, build_up, climax, outro)
    - Automatic 2.5s smooth audio crossfade between Act track changes
    - Optional subtle SFX transition layer (05_sfx_textures) at act boundaries
    - Dynamic ducking (~12–15%) during VO captions/dialogue & swells (~38–45%) on breathing_room
    """
    if not music_cues or not timeline or total_runtime_sec <= 0.1:
        return None

    import numpy as np

    sr = 48000
    xfade_sec = max(0.2, float(music_cfg.get("crossfade_sec", 2.5)))
    xfade_frames = int(round(xfade_sec * sr))
    total_frames = int(math.ceil(total_runtime_sec * sr))
    music_cache = work_dir / "render_cache"
    music_cache.mkdir(parents=True, exist_ok=True)

    # Group contiguous timeline segments into Act spans
    act_spans: list[dict[str, Any]] = []
    for seg in timeline:
        act = seg["act"]
        if not act_spans or act_spans[-1]["act"] != act:
            act_spans.append({"act": act, "start": seg["timeline_start"], "end": seg["timeline_end"]})
        else:
            act_spans[-1]["end"] = seg["timeline_end"]

    # Index cues by act name
    cue_by_act: dict[str, dict[str, Any]] = {}
    for cue in music_cues:
        act_key = str(cue.get("act") or "").strip().lower()
        if act_key:
            cue_by_act[act_key] = cue

    # Resolve each span's track (carry forward previous if an act isn't explicitly listed)
    canvas = np.zeros((total_frames, 2), dtype=np.float32)
    sfx_canvas = np.zeros((total_frames, 2), dtype=np.float32)
    wav_cache: dict[str, Any] = {}

    def _load_wav(path_str: str, offset: float = 0.0, tag: str = "cue") -> Any | None:
        key = f"{path_str}@{offset:.2f}"
        if key in wav_cache:
            return wav_cache[key]
        p = (root / path_str).resolve() if not Path(path_str).is_absolute() else Path(path_str).resolve()
        if not p.exists() or not p.is_file():
            print(f"  [WARN] Music/SFX file not found: {path_str}", flush=True)
            wav_cache[key] = None
            return None
        digest = hashlib.md5(key.encode("utf-8")).hexdigest()[:10]
        dest = music_cache / f"{tag}_{digest}.wav"
        if not _decode_audio_to_wav(p, dest, sr=sr, start_offset=offset):
            wav_cache[key] = None
            return None
        with wave.open(str(dest), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2)
        wav_cache[key] = arr if len(arr) > 0 else None
        return wav_cache[key]

    resolved_count = 0
    for span_idx, span in enumerate(act_spans):
        act_name = span["act"]
        cue = cue_by_act.get(act_name)
        if not cue or not cue.get("track"):
            continue

        arr = _load_wav(str(cue["track"]), float(cue.get("start_offset", 0.0)), tag="bgm_cue")
        if arr is None:
            continue
        resolved_count += 1

        # Extend cue slightly past boundaries to accommodate smooth crossfade
        half_xf = xfade_frames // 2
        s_frame = max(0, int(round(span["start"] * sr)) - (half_xf if span_idx > 0 else 0))
        e_frame = min(total_frames, int(round(span["end"] * sr)) + (half_xf if span_idx < len(act_spans) - 1 else 0))
        need_frames = max(0, e_frame - s_frame)
        if need_frames <= 0:
            continue

        # Loop track cleanly if shorter than needed act block
        if len(arr) < need_frames:
            block = arr.copy()
            while len(block) < need_frames:
                xf = min(xfade_frames, len(block) // 3, len(arr) // 3)
                if xf > 100:
                    fo = np.linspace(1.0, 0.0, xf, dtype=np.float32)[:, None]
                    fi = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
                    overlap = block[-xf:] * fo + arr[:xf] * fi
                    block = np.vstack([block[:-xf], overlap, arr[xf:]])
                else:
                    block = np.vstack([block, arr])
            block = block[:need_frames]
        else:
            block = arr[:need_frames].copy()

        # Apply smooth crossfade ramps at start/end of act block
        if span_idx > 0:
            fi_len = min(xfade_frames, len(block) // 2)
            if fi_len > 1:
                block[:fi_len] *= np.linspace(0.0, 1.0, fi_len, dtype=np.float32)[:, None]
        if span_idx < len(act_spans) - 1:
            fo_len = min(xfade_frames, len(block) // 2)
            if fo_len > 1:
                block[-fo_len:] *= np.linspace(1.0, 0.0, fo_len, dtype=np.float32)[:, None]

        canvas[s_frame:e_frame] += block

        # Optional SFX transition texture at act boundary
        sfx_rel = cue.get("sfx")
        if sfx_rel:
            sfx_arr = _load_wav(str(sfx_rel), 0.0, tag="sfx_cue")
            if sfx_arr is not None:
                sfx_vol = float(cue.get("sfx_volume", 0.25))
                sfx_pos = str(cue.get("sfx_position", "end")).lower()
                sfx_len = min(len(sfx_arr), int(12.0 * sr))
                sfx_seg = sfx_arr[:sfx_len].copy() * sfx_vol
                fade_n = min(int(0.6 * sr), sfx_len // 3)
                if fade_n > 1:
                    sfx_seg[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)[:, None]
                    sfx_seg[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
                if sfx_pos == "start":
                    pos = max(0, int(round(span["start"] * sr)) - int(0.5 * sr))
                else:
                    pos = max(0, int(round(span["end"] * sr)) - sfx_len // 2)
                end_pos = min(total_frames, pos + sfx_len)
                copy_len = end_pos - pos
                if copy_len > 0:
                    sfx_canvas[pos:end_pos] += sfx_seg[:copy_len]

    if resolved_count == 0:
        return None

    ctrl_hz = 100
    smoothed, n_ctrl = build_volume_envelope(timeline, total_runtime_sec, music_cfg, ctrl_hz=ctrl_hz)
    ctrl_times = np.linspace(0.0, total_runtime_sec, n_ctrl, dtype=np.float32)
    sample_times = np.linspace(0.0, total_runtime_sec, total_frames, dtype=np.float32)
    sample_gain = np.interp(sample_times, ctrl_times, np.array(smoothed, dtype=np.float32))

    mixed = canvas * sample_gain[:, None] + sfx_canvas
    shaped = np.clip(mixed, -32767.0, 32767.0).astype(np.int16)

    out_bgm_wav = music_cache / "bgm_multitrack_master.wav"
    with wave.open(str(out_bgm_wav), "wb") as out_wf:
        out_wf.setnchannels(2)
        out_wf.setsampwidth(2)
        out_wf.setframerate(sr)
        out_wf.writeframes(shaped.tobytes())
    return out_bgm_wav


def build_dynamic_music_bed(
    tracks: list[Path],
    timeline: list[dict[str, Any]],
    total_runtime_sec: float,
    music_cfg: dict[str, Any],
    work_dir: Path,
) -> Path | None:
    """
    Build a sample-accurate 48kHz stereo WAV music bed with:
    - Seamless crossfade looping across 1 or more tracks to cover total_runtime_sec
    - Smooth S-curve ducking (~12–15%) during VO captions or live dialogue
    - Smooth S-curve swells (~35–45%) during breathing_room: true without dialogue
    - Master fade-in and fade-out
    """
    if not tracks or total_runtime_sec <= 0.1:
        return None

    sr = 48000
    duck_vol = float(music_cfg.get("duck_volume", 0.13))
    swell_vol = float(music_cfg.get("swell_volume", 0.40))
    neutral_vol = float(music_cfg.get("neutral_volume", round((duck_vol + swell_vol) * 0.45, 3)))
    start_offset = max(0.0, float(music_cfg.get("start_offset", 0.0)))
    master_fade_in = max(0.1, float(music_cfg.get("fade_in", 1.8)))
    master_fade_out = max(0.2, float(music_cfg.get("fade_out", 3.5)))

    decoded_wavs: list[Path] = []
    music_cache = work_dir / "render_cache"
    music_cache.mkdir(parents=True, exist_ok=True)

    for idx, tr in enumerate(tracks):
        dec_wav = music_cache / f"bgm_src_{idx:02d}.wav"
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            f"{start_offset:.3f}" if idx == 0 and start_offset > 0 else "0",
            "-i",
            str(tr),
            "-vn",
            "-ac",
            "2",
            "-ar",
            str(sr),
            "-c:a",
            "pcm_s16le",
            "-y",
            str(dec_wav),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 and dec_wav.exists() and dec_wav.stat().st_size > 44:
            decoded_wavs.append(dec_wav)

    if not decoded_wavs:
        return None

    out_bgm_wav = music_cache / "bgm_shaped_master.wav"
    total_frames = int(math.ceil(total_runtime_sec * sr))

    # Build envelope at 100 Hz control rate (10ms steps), then smooth with 0.85s Hann window
    ctrl_hz = 100
    n_ctrl = max(2, int(math.ceil(total_runtime_sec * ctrl_hz)) + 1)
    env = [neutral_vol] * n_ctrl

    for seg in timeline:
        s_idx = max(0, int(round(seg["timeline_start"] * ctrl_hz)))
        e_idx = min(n_ctrl, int(round(seg["timeline_end"] * ctrl_hz)))
        if seg["breathing_room"] and not seg["has_dialogue"] and not seg["vo_caption"]:
            target = swell_vol
        elif seg["has_dialogue"] or seg["vo_caption"]:
            target = duck_vol
        else:
            target = neutral_vol
        for i in range(s_idx, e_idx):
            env[i] = target

    # Anticipatory pre-duck & post-hold (0.35s) around VO/dialogue pockets so voices enter cleanly
    pad_steps = int(round(0.35 * ctrl_hz))
    ducks = [i for i, v in enumerate(env) if v <= duck_vol + 1e-4]
    for i in ducks:
        lo = max(0, i - pad_steps)
        hi = min(n_ctrl, i + pad_steps + 1)
        for j in range(lo, hi):
            if env[j] > duck_vol:
                env[j] = duck_vol

    # Smooth with a 0.85s Hann kernel (zero abrupt gain steps)
    win_len = max(3, int(round(0.85 * ctrl_hz)))
    if win_len % 2 == 0:
        win_len += 1
    half = win_len // 2
    kernel = [0.5 * (1.0 - math.cos(2.0 * math.pi * k / (win_len - 1))) for k in range(win_len)]
    k_sum = sum(kernel) or 1.0
    kernel = [k / k_sum for k in kernel]

    smoothed: list[float] = [0.0] * n_ctrl
    for i in range(n_ctrl):
        acc = 0.0
        for k_i, w in enumerate(kernel):
            src_i = min(n_ctrl - 1, max(0, i + k_i - half))
            acc += env[src_i] * w
        smoothed[i] = acc

    # Apply master fade-in and fade-out
    fi_steps = max(1, int(round(master_fade_in * ctrl_hz)))
    fo_steps = max(1, int(round(master_fade_out * ctrl_hz)))
    for i in range(min(fi_steps, n_ctrl)):
        t_norm = i / fi_steps
        smoothed[i] *= 0.5 * (1.0 - math.cos(math.pi * t_norm))
    for i in range(min(fo_steps, n_ctrl)):
        idx_end = n_ctrl - 1 - i
        if idx_end >= 0:
            t_norm = i / fo_steps
            smoothed[idx_end] *= 0.5 * (1.0 - math.cos(math.pi * t_norm))

    try:
        import numpy as np

        track_arrays: list[Any] = []
        for wav_p in decoded_wavs:
            with wave.open(str(wav_p), "rb") as wf:
                raw = wf.readframes(wf.getnframes())
                arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2)
                if len(arr) > 0:
                    track_arrays.append(arr)

        if not track_arrays:
            return None

        xfade_frames = int(2.5 * sr)
        assembled = track_arrays[0].copy()
        tr_idx = 1
        while len(assembled) < total_frames + sr:
            nxt = track_arrays[tr_idx % len(track_arrays)]
            tr_idx += 1
            xf = min(xfade_frames, len(assembled) // 3, len(nxt) // 3)
            if xf > 100:
                fade_out_curve = np.linspace(1.0, 0.0, xf, dtype=np.float32)[:, None]
                fade_in_curve = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
                overlap = assembled[-xf:] * fade_out_curve + nxt[:xf] * fade_in_curve
                assembled = np.vstack([assembled[:-xf], overlap, nxt[xf:]])
            else:
                assembled = np.vstack([assembled, nxt])

        assembled = assembled[:total_frames]
        ctrl_times = np.linspace(0.0, total_runtime_sec, n_ctrl, dtype=np.float32)
        sample_times = np.linspace(0.0, total_runtime_sec, total_frames, dtype=np.float32)
        sample_gain = np.interp(sample_times, ctrl_times, np.array(smoothed, dtype=np.float32))
        shaped = np.clip(assembled * sample_gain[:, None], -32767.0, 32767.0).astype(np.int16)

        with wave.open(str(out_bgm_wav), "wb") as out_wf:
            out_wf.setnchannels(2)
            out_wf.setsampwidth(2)
            out_wf.setframerate(sr)
            out_wf.writeframes(shaped.tobytes())
        return out_bgm_wav

    except ImportError:
        # Pure-stdlib streaming fallback if numpy is unavailable
        all_samples = array("h")
        for wav_p in decoded_wavs:
            with wave.open(str(wav_p), "rb") as wf:
                raw = wf.readframes(wf.getnframes())
                chunk = array("h")
                chunk.frombytes(raw)
                if sys.byteorder != "little":
                    chunk.byteswap()
                all_samples.extend(chunk)
        if len(all_samples) == 0:
            return None

        src_frames = len(all_samples) // 2
        out_samples = array("h")
        for f_idx in range(total_frames):
            c_pos = (f_idx / sr) * ctrl_hz
            c_i = min(n_ctrl - 1, int(c_pos))
            gain = smoothed[c_i]
            s_i = (f_idx % src_frames) * 2
            l_val = int(max(-32767, min(32767, round(all_samples[s_i] * gain))))
            r_val = int(max(-32767, min(32767, round(all_samples[s_i + 1] * gain))))
            out_samples.append(l_val)
            out_samples.append(r_val)

        if sys.byteorder != "little":
            out_samples.byteswap()
        with wave.open(str(out_bgm_wav), "wb") as out_wf:
            out_wf.setnchannels(2)
            out_wf.setsampwidth(2)
            out_wf.setframerate(sr)
            out_wf.writeframes(out_samples.tobytes())
        return out_bgm_wav


def write_srt_and_narration_script(
    plan: dict[str, Any],
    timeline: list[dict[str, Any]],
    metrics: dict[str, Any],
    srt_path: Path,
    script_path: Path,
) -> int:
    """Write output/captions.srt and output/narration_script.md. Returns SRT cue count."""
    srt_entries: list[str] = []
    cue_idx = 0

    for seg in timeline:
        vo = seg["vo_caption"]
        if not vo:
            continue
        cue_idx += 1
        pad_in = min(float(seg.get("caption_offset_in", 0.20)), seg["duration_sec"] * 0.25)
        pad_out = min(float(seg.get("caption_offset_out", 0.15)), seg["duration_sec"] * 0.25)
        c_start = seg["timeline_start"] + pad_in
        c_end = max(c_start + 0.40, seg["timeline_end"] - pad_out)
        wrapped = wrap_cinema_caption(vo)
        srt_entries.append(
            f"{cue_idx}\n{format_srt_timestamp(c_start)} --> {format_srt_timestamp(c_end)}\n{wrapped}\n"
        )

    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text("\n".join(srt_entries), encoding="utf-8")

    title = str(plan.get("title") or "Untitled Documentary Film")
    lines: list[str] = [
        f"# Voiceover Recording Guide — {title}",
        "",
        f"- **Total Runtime:** `{format_timecode_mmss(metrics['total_runtime_sec'])}` (`{metrics['total_runtime_sec']:.1f}s`)",
        f"- **Breathing Room:** `{metrics['breathing_room_pct']:.1f}%` (`{metrics['breathing_room_sec']:.1f}s` un-narrated cinema holds & music swells)",
        f"- **Voiceover Beats:** `{metrics['vo_beats_count']}` (Strictly English)",
        f"- **Editorial Graphics:** `{metrics.get('editorial_graphics_pct', 0.0):.1f}%` of runtime "
        f"(`{metrics.get('chapter_cards_count', 0)}` chapters, `{metrics.get('location_stamps_count', 0)}` stamps, "
        f"`{metrics.get('callouts_count', 0)}` callouts, `{metrics.get('push_ins_count', 0)}` slow push-ins)",
        f"- **Delivery Direction:** Warm journalistic clarity + grounded late-night human cadence. Do not rush; honor every `[BREATHING ROOM — DO NOT SPEAK]` pause.",
        "",
        "---",
        "",
    ]

    current_act = None
    for seg in timeline:
        act_label = seg["act"].upper().replace("_", " ")
        if act_label != current_act:
            current_act = act_label
            lines.append(f"## ACT: {current_act}")
            lines.append("")

        tc = f"{format_timecode_mmss(seg['timeline_start'])} – {format_timecode_mmss(seg['timeline_end'])}"
        dur_s = f"{seg['duration_sec']:.1f}s"
        note = str(seg.get("director_note") or "").strip()
        note_suffix = f" — *{note}*" if note else ""

        editorial_tags: list[str] = []
        if seg.get("chapter_card"):
            cc = seg["chapter_card"]
            editorial_tags.append(f"`[CHAPTER {cc.get('number', '01')}: {cc.get('title', '')}]`")
        if seg.get("location_stamp"):
            ls = seg["location_stamp"]
            ls_txt = ls.get("text", "") if isinstance(ls, dict) else str(ls)
            editorial_tags.append(f"`[STAMP: {ls_txt}]`")
        if seg.get("callout_text"):
            co = seg["callout_text"]
            co_txt = co.get("text", "") if isinstance(co, dict) else str(co)
            editorial_tags.append(f"`[CALLOUT: {co_txt}]`")
        if seg.get("motion") == "slow_push_in":
            editorial_tags.append("`[PUSH-IN 1.07x]`")
        editorial_prefix = (" ".join(editorial_tags) + " ") if editorial_tags else ""

        if seg["vo_caption"]:
            wc = len(re.findall(r"\S+", seg["vo_caption"]))
            lines.append(f"- **`[{tc}]` ({dur_s} | {wc}w | `{seg['source_rel']}`)** {editorial_prefix}{note_suffix}")
            lines.append(f"  > **VO:** \"{seg['vo_caption']}\"")
        elif seg["has_dialogue"]:
            lines.append(
                f"- **`[{tc}]` ({dur_s} | `{seg['source_rel']}`)** — `[LIVE DIALOGUE — DO NOT SPEAK]` {editorial_prefix}{note_suffix}"
            )
        else:
            lines.append(
                f"- **`[{tc}]` ({dur_s} | `{seg['source_rel']}`)** — `[BREATHING ROOM — DO NOT SPEAK]` *(music swells)* {editorial_prefix}{note_suffix}"
            )
        lines.append("")

    script_path.write_text("\n".join(lines), encoding="utf-8")
    return cue_idx


def build_color_grade_filter(
    preset_name: str,
    lut_path: Path | None,
    film_grain: bool,
    root: Path,
    film_halation: bool = False,
) -> str:
    """Invoke the canonical assets/color/film_print_grade.py (build_film_print_grade) + warm_negative_film.cube."""
    if preset_name == "none":
        return "[0:v:0]format=yuv420p[vout]"
    canonical_lut = lut_path or (root / "assets" / "color" / "warm_negative_film.cube")
    return build_film_print_grade("0:v:0", "vout", canonical_lut)


def format_ass_timestamp(seconds: float) -> str:
    s = max(0.0, seconds)
    return f"{int(s // 3600)}:{int((s % 3600) // 60):02d}:{s % 60:05.2f}"


def resolve_verified_fonts_dir(root: Path, film_dir: Path | None, explicit_fonts_dir: Path | None) -> tuple[Path, str]:
    """
    Locate a verified cinema serif font directory (ZERO silent fallbacks).
    Returns (fonts_dir, font_family_name) or raises RuntimeError.
    """
    candidates: list[Path] = []
    if explicit_fonts_dir:
        candidates.append(explicit_fonts_dir)
    if film_dir:
        candidates.append(film_dir / "project" / "fonts")
    candidates.append(root / "assets" / "fonts")

    for d in candidates:
        verified = film_validator.discover_verified_fonts([d])
        if verified:
            # Prefer Cormorant Garamond, then EB Garamond, then Libre Baskerville
            for pref in ("Cormorant Garamond", "EB Garamond", "Libre Baskerville"):
                for p, fam in verified:
                    if pref.lower() in fam.lower() or pref.lower().replace(" ", "") in p.stem.lower():
                        return d.resolve(), pref
            return d.resolve(), verified[0][1].split(",")[0].strip()

    raise RuntimeError(
        "CRITICAL FONT FAILURE: No verified cinema serif font (.ttf/.otf for "
        "Cormorant Garamond, EB Garamond, or Libre Baskerville) found in film_XX/project/fonts/ "
        "or assets/fonts/. Run `python3 tools/ensure_cinema_fonts.py` first."
    )


def write_cinema_ass_subtitles(
    plan: dict[str, Any],
    timeline: list[dict[str, Any]],
    ass_path: Path,
    width: int,
    height: int,
    font_name: str,
) -> int:
    """
    Generate cinema theatrical serif .ass subtitles:
    - Verified serif font (Cormorant Garamond / EB Garamond / Libre Baskerville)
    - Warm cinema off-white #F3EFE6 (&H00E6EFF3)
    - Sentence case, ~3.7% frame height (40px on 1080p), subtle +0.02em letter-spacing
    - Soft diffused drop shadow (&H59000000) ONLY — ZERO background boxes, ZERO thick outlines
    - Bottom safe zone (MarginV ~8.9% of frame height), absent during silent holds
    """
    font_size = max(24, int(round(height * 0.037)))  # 40px on 1080p (~3.7%)
    margin_v = int(round(height * 0.089))            # 96px on 1080p (~8.9%)
    margin_lr = int(round(width * 0.073))            # 140px on 1920w
    title = str(plan.get("title") or "Documentary Film")

    lines = [
        f"""[Script Info]
Title: {title}
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: {width}
PlayResY: {height}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cinema,{font_name},{font_size},&H00E6EFF3,&H00E6EFF3,&H00000000,&H59000000,0,0,0,0,100,100,0.85,0,1,0,1.9,2,{margin_lr},{margin_lr},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ]

    cue_idx = 0
    for seg in timeline:
        vo = seg["vo_caption"]
        if not vo or seg.get("breathing_room") or seg.get("has_dialogue"):
            continue
        cue_idx += 1
        pad_in = min(float(seg.get("caption_offset_in", 0.20)), seg["duration_sec"] * 0.25)
        pad_out = min(float(seg.get("caption_offset_out", 0.15)), seg["duration_sec"] * 0.25)
        c_start = seg["timeline_start"] + pad_in
        c_end = max(c_start + 0.40, seg["timeline_end"] - pad_out)
        wrapped = wrap_cinema_caption(vo).replace("\n", "\\N")
        lines.append(
            f"Dialogue: 0,{format_ass_timestamp(c_start)},{format_ass_timestamp(c_end)},"
            f"Cinema,,0,0,0,,{{\\fad(150,150)\\shad2.0\\blur0.7}}{wrapped}\n"
        )

    ass_path.parent.mkdir(parents=True, exist_ok=True)
    ass_path.write_text("".join(lines), encoding="utf-8")
    return cue_idx


def build_cinema_subtitle_filter(ass_path: Path, fonts_dir: Path, root: Path) -> str:
    escaped_ass = escape_ffmpeg_filter_path(ass_path, base_dir=root)
    escaped_fonts = escape_ffmpeg_filter_path(fonts_dir, base_dir=root)
    return f"ass=filename={escaped_ass}:fontsdir={escaped_fonts}"


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="render_docu.py",
        description=(
            "Run mandatory pre-render validation (tools/validate_film_build.py) and render graded, "
            "broadcast-mastered (-14 LUFS / -1.0 dBTP) documentary masters with verified cinema serif subtitles."
        ),
    )
    parser.add_argument(
        "--film-dir",
        default=None,
        help="Path to isolated film_XX project folder (auto-discovers raw_clips/, scripts/, subtitles/, exports/).",
    )
    parser.add_argument(
        "--plan",
        default=None,
        help="Path to edit_plan.json (default: <film-dir>/project/timelines/edit_plan.json or work/edit_plan.json).",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory for final deliverables (default: <film-dir>/exports or ./output).",
    )
    parser.add_argument(
        "--script",
        default=None,
        help="Path to locked approved narration_script.md for exact word-diff caption lock verification.",
    )
    parser.add_argument(
        "--subtitles",
        default=None,
        help="Optional pre-locked .ass subtitle path (if omitted, generates verified serif .ass from plan).",
    )
    parser.add_argument(
        "--fonts-dir",
        default=None,
        help="Explicit directory containing verified cinema serif .ttf/.otf files (default: film_XX/project/fonts or assets/fonts).",
    )
    parser.add_argument(
        "--raw-dir",
        default=None,
        help="Path to raw_clips directory for 100%% library utilization & zero-recycling audit.",
    )
    parser.add_argument(
        "--preset",
        choices=list(COLOR_PRESETS.keys()),
        default=None,
        help="Override color preset from edit_plan.json (grade_gold_200, none).",
    )
    parser.add_argument(
        "--lut",
        default=None,
        help="Optional path to a custom .cube 3D LUT file (overrides edit_plan.json lut_path).",
    )
    parser.add_argument(
        "--aspect",
        choices=["16:9", "9:16"],
        default=None,
        help="Override target aspect ratio (16:9 -> 1920x1080, 9:16 -> 1080x1920).",
    )
    parser.add_argument(
        "--fit-mode",
        choices=["contain", "cover", "blur_bg"],
        default="contain",
        help="Default framing mode when clip orientation differs from project aspect (default: contain).",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Run Director's Audit + tools/validate_film_build.py pre-render gate and exit without rendering.",
    )
    parser.add_argument(
        "--require-previews",
        action="store_true",
        help="Require >= 2 preview still frames in exports/ or project/qc/ before full render.",
    )
    parser.add_argument(
        "--relax-breathing-bounds",
        action="store_true",
        help="Downgrade 35%%–45%% breathing room check from hard error to warning.",
    )
    parser.add_argument(
        "--allow-partial-acts",
        action="store_true",
        help="Suppress warning when edit_plan.json omits one of the 5 standard acts.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-render all cached normalized segments from scratch.",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    root = find_project_root()
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            print(f"[ERROR] Required system binary '{tool}' not found in PATH.", file=sys.stderr)
            return 2

    film_dir: Path | None = None
    if args.film_dir:
        film_dir = (root / args.film_dir).resolve() if not Path(args.film_dir).is_absolute() else Path(args.film_dir).resolve()

    plan_arg = args.plan or (
        str(film_dir / "project" / "timelines" / "edit_plan.json") if film_dir else "work/edit_plan.json"
    )
    plan_path = (root / plan_arg).resolve() if not Path(plan_arg).is_absolute() else Path(plan_arg).resolve()
    if not plan_path.exists():
        print(f"[ERROR] Edit plan not found: {plan_path}", file=sys.stderr)
        return 1

    # Infer film_dir from plan_path if inside film_XX/
    if film_dir is None:
        for parent in plan_path.parents:
            if re.match(r"^film_\d+(?:_|$)", parent.name):
                film_dir = parent
                break

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    timeline, metrics, warnings, errors = validate_edit_plan(
        plan=plan,
        root=root,
        strict_bounds=not args.relax_breathing_bounds,
        allow_partial_acts=args.allow_partial_acts,
    )

    print("=== DIRECTOR'S AUDIT REPORT ===", flush=True)
    if metrics:
        print(
            f"  Segments: {metrics['segment_count']} | "
            f"Runtime: {metrics['total_runtime_sec']:.1f}s ({format_timecode_mmss(metrics['total_runtime_sec'])}) | "
            f"Breathing Room: {metrics['breathing_room_pct']:.1f}% | "
            f"VO Beats: {metrics['vo_beats_count']}",
            flush=True,
        )
        print(f"  Acts Present: {', '.join(metrics['acts_present']) or 'none'}", flush=True)

    for w in warnings:
        print(f"  [WARN] {w}", flush=True)
    for e in errors:
        print(f"  [FAIL] {e}", file=sys.stderr, flush=True)

    if errors:
        print("\n[ABORT] Fix the audit errors in edit_plan.json before rendering.", file=sys.stderr)
        return 1

    aspect = args.aspect or str(plan.get("aspect_ratio") or "16:9").strip()
    if aspect == "9:16":
        width, height = 1080, 1920
    else:
        aspect = "16:9"
        width, height = 1920, 1080

    # Resolve & verify cinema serif font (HARD FAIL if missing or sans-serif)
    explicit_fonts_dir = (
        (root / args.fonts_dir).resolve()
        if args.fonts_dir and not Path(args.fonts_dir).is_absolute()
        else (Path(args.fonts_dir).resolve() if args.fonts_dir else None)
    )
    try:
        verified_fonts_dir, verified_font_name = resolve_verified_fonts_dir(root, film_dir, explicit_fonts_dir)
    except RuntimeError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    out_arg = args.output_dir or (str(film_dir / "exports") if film_dir else "output")
    out_dir = (root / out_arg).resolve() if not Path(out_arg).is_absolute() else Path(out_arg).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    sub_dir = (film_dir / "subtitles") if film_dir else out_dir
    sub_dir.mkdir(parents=True, exist_ok=True)
    srt_path = sub_dir / "captions.srt"
    ass_path = (
        (root / args.subtitles).resolve()
        if args.subtitles and not Path(args.subtitles).is_absolute()
        else (Path(args.subtitles).resolve() if args.subtitles else (sub_dir / "captions.ass"))
    )
    script_out_path = (film_dir / "scripts" / "narration_script_generated.md") if film_dir else (out_dir / "narration_script.md")
    locked_script_path: Path | None = None
    if args.script:
        locked_script_path = (root / args.script).resolve() if not Path(args.script).is_absolute() else Path(args.script).resolve()
    elif film_dir and (film_dir / "scripts" / "narration_script.md").is_file():
        locked_script_path = film_dir / "scripts" / "narration_script.md"

    # Generate SRT & verified cinema serif ASS if user did not supply a pre-locked ASS
    cue_count = write_srt_and_narration_script(plan, timeline, metrics, srt_path, script_out_path)
    if not args.subtitles:
        write_cinema_ass_subtitles(plan, timeline, ass_path, width, height, verified_font_name)
    print(
        f"\n[text] Verified serif subtitles ready: {ass_path.name} ({cue_count} cue(s), "
        f"font='{verified_font_name}', fontsdir='{verified_fonts_dir}')",
        flush=True,
    )

    # MANDATORY PRE-RENDER GATE: invoke tools/validate_film_build.py
    validator_script = root / "tools" / "validate_film_build.py"
    val_cmd = [
        sys.executable,
        str(validator_script),
        "--plan",
        str(plan_path),
        "--subtitles",
        str(ass_path),
        "--fonts-dir",
        str(verified_fonts_dir),
        "--render-script",
        str(Path(__file__).resolve()),
    ]
    if film_dir:
        val_cmd.extend(["--film-dir", str(film_dir)])
    if args.raw_dir:
        val_cmd.extend(["--raw-dir", str(args.raw_dir)])
    if locked_script_path:
        val_cmd.extend(["--script", str(locked_script_path)])
    if args.require_previews:
        val_cmd.append("--require-previews")

    print("\n[GATE] Running mandatory pre-render validator (tools/validate_film_build.py)...", flush=True)
    gate_proc = subprocess.run(val_cmd, cwd=str(root))
    if gate_proc.returncode != 0:
        print(
            "\n[ABORT] Pre-render validation gate BLOCKED rendering. Fix all violations above before exporting.",
            file=sys.stderr,
        )
        return gate_proc.returncode

    if args.validate_only:
        print("\n[PASS] Build passed Director's Audit + tools/validate_film_build.py pre-render gate.", flush=True)
        return 0

    fps = int(plan.get("fps") or 24)
    default_canonical_lut = root / "assets" / "color" / "warm_negative_film.cube"
    default_preset_name = "grade_gold_200"
    color_preset = args.preset or str(plan.get("color_preset") or default_preset_name).strip().lower()
    if color_preset not in COLOR_PRESETS:
        print(f"[WARN] Unknown color_preset '{color_preset}', using canonical '{default_preset_name}'.")
        color_preset = default_preset_name

    lut_raw = args.lut or plan.get("lut_path")
    lut_path: Path | None = None
    if lut_raw and str(lut_raw).strip().lower() != "auto":
        cand = (root / str(lut_raw)).resolve() if not Path(str(lut_raw)).is_absolute() else Path(str(lut_raw)).resolve()
        if not cand.exists():
            print(f"[ERROR] Custom .cube LUT not found: {cand}", file=sys.stderr)
            return 1
        lut_path = cand
    elif color_preset == "grade_gold_200" and default_canonical_lut.exists():
        lut_path = default_canonical_lut

    film_grain = bool(plan.get("film_grain", True))
    film_halation = bool(plan.get("film_halation", lut_path is not None))

    work_dir = root / "work"
    cache_dir = work_dir / "render_cache"
    clean_mp4 = out_dir / "docu_final_clean.mp4"
    captioned_mp4 = out_dir / "docu_final_captioned.mp4"

    # Stage 1: Normalize segments
    print(f"\n[stage 1] Normalizing {len(timeline)} segment(s) to {width}x{height} @ {fps}fps...", flush=True)
    seg_files = render_normalized_segments(
        timeline=timeline,
        cache_dir=cache_dir,
        root=root,
        width=width,
        height=height,
        fps=fps,
        default_fit_mode=args.fit_mode,
        force=args.force,
    )

    concat_list_path = cache_dir / "concat_list.txt"
    concat_lines = []
    for sf in seg_files:
        safe_p = sf.resolve().as_posix().replace("'", r"'\''")
        concat_lines.append(f"file '{safe_p}'")
    concat_list_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    # Stage 2: Dynamic BGM shaping (multi-track music_cues or single/auto-looped track) + Master Color Grade + Loudnorm
    music_cues = plan.get("music_cues")
    bgm_wav: Path | None = None
    if isinstance(music_cues, list) and music_cues:
        print(
            f"\n[audio] Shaping multi-track Act-scored BGM across {len(music_cues)} cue(s) "
            f"(2.5s crossfades + duck/swell + optional SFX)...",
            flush=True,
        )
        bgm_wav = build_multitrack_music_bed(
            music_cues=music_cues,
            timeline=timeline,
            total_runtime_sec=metrics["total_runtime_sec"],
            music_cfg=plan.get("music") or {},
            root=root,
            work_dir=work_dir,
        )
    if bgm_wav is None:
        tracks = discover_music_tracks(plan, root)
        if tracks:
            print(
                f"\n[audio] Shaping dynamic BGM envelope across {len(tracks)} track(s): "
                f"{', '.join(t.name for t in tracks)} (duck + swell)...",
                flush=True,
            )
            bgm_wav = build_dynamic_music_bed(
                tracks=tracks,
                timeline=timeline,
                total_runtime_sec=metrics["total_runtime_sec"],
                music_cfg=plan.get("music") or {},
                work_dir=work_dir,
            )
        else:
            print("\n[audio] No BGM tracks in ./music — mastering natural documentary audio only.", flush=True)

    vf_grade = build_color_grade_filter(
        color_preset,
        lut_path,
        film_grain,
        root,
        film_halation=film_halation,
    )
    print(
        f"\n[stage 2] Mastering clean cut -> {clean_mp4.name} "
        f"(preset='{color_preset}', lut={lut_path.name if lut_path else 'none'}, "
        f"halation={film_halation}, grain={film_grain}, loudnorm=-14 LUFS / -1.0 dBTP)...",
        flush=True,
    )

    if bgm_wav is not None and bgm_wav.exists():
        master_cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list_path),
            "-i",
            str(bgm_wav),
            "-filter_complex",
            (
                f"{vf_grade};"
                f"[0:a:0][1:a:0]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                f"loudnorm=I=-14:TP=-1.0:LRA=11[aout]"
            ),
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-y",
            str(clean_mp4),
        ]
    else:
        master_cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list_path),
            "-filter_complex",
            f"{vf_grade};[0:a:0]loudnorm=I=-14:TP=-1.0:LRA=11[aout]",
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-y",
            str(clean_mp4),
        ]

    proc = subprocess.run(master_cmd, cwd=str(root), capture_output=True, text=True)
    if proc.returncode != 0 or not clean_mp4.exists():
        print(f"[ERROR] Failed rendering {clean_mp4.name}:\n{proc.stderr}", file=sys.stderr)
        return 1

    # Stage 3: Burn verified cinema serif subtitles -> docu_final_captioned.mp4 (copying mastered audio stream)
    print(f"[stage 3] Burning verified {verified_font_name} serif subtitles -> {captioned_mp4.name}...", flush=True)
    if cue_count > 0:
        sub_filter = build_cinema_subtitle_filter(ass_path, verified_fonts_dir, root)
        sub_cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(clean_mp4),
            "-vf",
            sub_filter,
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-c:a",
            "copy",
            "-y",
            str(captioned_mp4),
        ]
        proc_sub = subprocess.run(sub_cmd, cwd=str(root), capture_output=True, text=True)
        if proc_sub.returncode != 0 or not captioned_mp4.exists():
            print(f"[ERROR] Failed burning subtitles into {captioned_mp4.name}:\n{proc_sub.stderr}", file=sys.stderr)
            return 1
    else:
        shutil.copy2(clean_mp4, captioned_mp4)

    # Post-Master Broadcast Audio Loudness Verification Gate (-14.0 LUFS +/- 1.0, <= -1.0 dBTP)
    print("\n[GATE] Verifying broadcast audio master (-14.0 LUFS ± 1.0, <= -1.0 dBTP)...", flush=True)
    post_res = film_validator.ValidationResult()
    film_validator.check_audio_loudness(clean_mp4, plan, require_audio=True, res=post_res)
    for line in post_res.info:
        print(f"  [PASS] {line}", flush=True)
    for err in post_res.errors:
        print(f"  [FAIL] {err}", file=sys.stderr, flush=True)
    if not post_res.passed:
        print("[ABORT] Final master audio failed broadcast loudness compliance!", file=sys.stderr)
        return 1

    print("\n=== RENDER COMPLETE ===", flush=True)
    for deliverable in (captioned_mp4, clean_mp4, ass_path, srt_path):
        sz_mb = deliverable.stat().st_size / (1024 * 1024)
        print(f"  [OK] {deliverable.relative_to(root).as_posix()} ({sz_mb:.2f} MB)", flush=True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
