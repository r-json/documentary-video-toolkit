#!/usr/bin/env python3
"""
analyze_reference_videos.py — Quantitative Style Distillation & Reverse-Engineering Analyzer
for Group 1 (Story, Pacing, Hooks & Breathing Room) and Group 2 (Color Grading & Framing).

Outputs (zero LLM tokens used):
- work/reference_analysis/reference_metrics.json           (Master quantitative metrics for Group 1 & Group 2)
- work/reference_analysis/group1_transcripts_digest.md (Cold Open 0-45s, Mid-Video Pivots, Outro last 45s)
- work/reference_analysis/sheets_group1/*.jpg          (3x3 compact contact sheets, 1280px wide)
- work/reference_analysis/sheets_group2/*.jpg          (3x4 compact contact sheets, 1280px wide)
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime as dt
import html
import json
import math
import re
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any

_WHISPER_LOCK = threading.Lock()
_WHISPER_MODEL: Any = None

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIDEO_EXTENSIONS = {".mp4", ".mkv", ".webm", ".mov", ".m4v"}

NON_SPEECH_TAG_RE = re.compile(
    r"^[\s♪♫\-\(\[\{]*(music|applause|laughter|silence|cheering|sighs?|gasps?|ambient|wind|rain|instrumental)[\s♪♫\-\)\]\}]*$",
    re.IGNORECASE,
)
BRACKET_TAG_RE = re.compile(r"\[[^\]]*\]|\([^\)]*\)|<[^>]+>|[♪♫]+")
SRT_TIME_RE = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})"
)
SHOWINFO_PTS_RE = re.compile(r"pts_time:([0-9]+(?:\.[0-9]+)?)")


def find_project_root() -> Path:
    cwd = Path.cwd().resolve()
    script_root = Path(__file__).resolve().parents[1]
    if (cwd / "reference").exists():
        return cwd
    if (script_root / "reference").exists():
        return script_root
    return cwd


def probe_video_meta(video_path: Path) -> dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {video_path.name}: {proc.stderr.strip()}")
    data = json.loads(proc.stdout or "{}")
    streams = data.get("streams") or []
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if v_stream is None:
        raise RuntimeError(f"No video stream in {video_path.name}")

    duration = 0.0
    for cand in (v_stream.get("duration"), (data.get("format") or {}).get("duration")):
        if cand is not None:
            try:
                duration = float(cand)
                if duration > 0:
                    break
            except (ValueError, TypeError):
                pass

    fps = 24.0
    rate_str = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "24/1"
    if "/" in rate_str:
        n_s, d_s = rate_str.split("/", 1)
        try:
            if float(d_s) != 0:
                fps = float(n_s) / float(d_s)
        except ValueError:
            pass

    # Load optional yt-dlp .info.json metadata
    info_meta: dict[str, Any] = {}
    info_candidates = sorted(video_path.parent.glob(f"{video_path.stem}*.info.json"))
    if info_candidates:
        try:
            info_meta = json.loads(info_candidates[0].read_text(encoding="utf-8"))
        except Exception:
            info_meta = {}

    return {
        "width": int(v_stream.get("width") or 0),
        "height": int(v_stream.get("height") or 0),
        "fps": round(fps, 3),
        "duration_sec": round(duration, 3),
        "has_audio": a_stream is not None,
        "video_id": info_meta.get("id") or extract_id_from_stem(video_path.stem),
        "title": info_meta.get("title") or video_path.stem,
        "uploader": info_meta.get("uploader") or info_meta.get("channel") or "Unknown",
        "webpage_url": info_meta.get("webpage_url") or "",
    }


def extract_id_from_stem(stem: str) -> str:
    m = re.match(r"^\d{2}_([A-Za-z0-9_-]{11})_", stem)
    return m.group(1) if m else stem[:16]


def format_mmss(sec: float) -> str:
    sec = max(0.0, float(sec))
    m = int(sec // 60)
    s = int(round(sec - m * 60))
    if s == 60:
        m += 1
        s = 0
    return f"{m:02d}:{s:02d}"


# ---------------------------------------------------------------------------
# Group 1: Scene Cut Detection & Pacing Metrics
# ---------------------------------------------------------------------------


def detect_scene_cuts(video_path: Path, duration_sec: float, threshold: float = 0.32) -> dict[str, Any]:
    """Run FFmpeg select='gt(scene,0.32)',showinfo and compute Cold Open / Body / Outro ASL."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-threads",
        "4",
        "-i",
        str(video_path),
        "-vf",
        f"scale=320:-2:flags=fast_bilinear,select='gt(scene,{threshold:.2f})',showinfo",
        "-an",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    raw_times: list[float] = []
    for line in (proc.stderr or "").splitlines():
        if "pts_time:" in line:
            m = SHOWINFO_PTS_RE.search(line)
            if m:
                t = float(m.group(1))
                if 0.15 < t < max(0.2, duration_sec - 0.15):
                    raw_times.append(round(t, 3))

    raw_times.sort()
    # Debounce sub-0.20s flash duplicates
    cuts: list[float] = []
    for t in raw_times:
        if not cuts or (t - cuts[-1]) >= 0.20:
            cuts.append(t)

    boundaries = [0.0] + cuts + [duration_sec]
    shots: list[tuple[float, float, float]] = []
    for i in range(len(boundaries) - 1):
        s, e = boundaries[i], boundaries[i + 1]
        if e > s:
            shots.append((s, e, round(e - s, 3)))

    def section_asl(win_start: float, win_end: float) -> tuple[float | None, int]:
        if win_end <= win_start + 0.5:
            return None, 0
        clipped_durs: list[float] = []
        cuts_in_win = sum(1 for c in cuts if win_start < c < win_end)
        for s, e, _ in shots:
            ov_s = max(s, win_start)
            ov_e = min(e, win_end)
            if ov_e - ov_s >= 0.15:
                clipped_durs.append(ov_e - ov_s)
        if not clipped_durs:
            return round(win_end - win_start, 2), 0
        return round(float(sum(clipped_durs) / len(clipped_durs)), 2), cuts_in_win

    cold_end = min(30.0, duration_sec)
    outro_start = max(cold_end, duration_sec - 45.0)
    body_start = cold_end
    body_end = outro_start if outro_start > body_start + 5.0 else duration_sec

    cold_asl, cold_cuts = section_asl(0.0, cold_end)
    body_asl, body_cuts = section_asl(body_start, body_end)
    outro_asl, outro_cuts = section_asl(outro_start, duration_sec)

    all_durs = [d for _, _, d in shots]
    overall_asl = round(float(np.mean(all_durs)), 2) if all_durs else round(duration_sec, 2)
    median_sl = round(float(np.median(all_durs)), 2) if all_durs else round(duration_sec, 2)
    cpm = round(len(cuts) / max(duration_sec / 60.0, 0.01), 2)

    return {
        "scene_threshold": threshold,
        "total_cuts": len(cuts),
        "cuts_per_minute": cpm,
        "overall_asl_sec": overall_asl,
        "median_shot_length_sec": median_sl,
        "cold_open_first_30s": {
            "window_sec": [0.0, round(cold_end, 2)],
            "cuts": cold_cuts,
            "asl_sec": cold_asl,
        },
        "body_middle": {
            "window_sec": [round(body_start, 2), round(body_end, 2)],
            "cuts": body_cuts,
            "asl_sec": body_asl,
        },
        "outro_last_45s": {
            "window_sec": [round(outro_start, 2), round(duration_sec, 2)],
            "cuts": outro_cuts,
            "asl_sec": outro_asl,
        },
        "cut_timestamps_sec": cuts,
    }


# ---------------------------------------------------------------------------
# Group 1: SRT Parsing, Rolling Auto-Sub De-duplication & Whisper Fallback
# ---------------------------------------------------------------------------


def choose_best_srt(video_path: Path) -> Path | None:
    prefix = video_path.stem
    srts = sorted(video_path.parent.glob(f"{prefix}*.srt"))
    if not srts:
        return None
    # Prefer en-orig or plain .en.srt over regional duplicates
    priority = [".en-orig.srt", ".en.srt", ".en-US.srt", ".en-GB.srt"]
    for p_ext in priority:
        for s in srts:
            if s.name.endswith(p_ext):
                return s
    return srts[0]


def parse_srt_time(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def clean_caption_line(line: str) -> str:
    txt = html.unescape(line).strip()
    if not txt:
        return ""
    if NON_SPEECH_TAG_RE.match(txt):
        return ""
    txt = BRACKET_TAG_RE.sub(" ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    if not txt or NON_SPEECH_TAG_RE.match(txt):
        return ""
    return txt


def remove_rolling_overlap(prev_words: list[str], curr_words: list[str]) -> list[str]:
    """
    Remove overlapping prefix in curr_words that repeats a suffix of prev_words
    (standard YouTube auto-generated rolling 2-line VTT/SRT behavior).
    """
    if not prev_words or not curr_words:
        return curr_words
    max_k = min(len(prev_words), len(curr_words), 24)
    prev_low = [w.lower().strip(".,!?\"'") for w in prev_words]
    curr_low = [w.lower().strip(".,!?\"'") for w in curr_words]
    for k in range(max_k, 0, -1):
        if prev_low[-k:] == curr_low[:k]:
            return curr_words[k:]
    return curr_words


def parse_and_dedupe_srt(srt_path: Path) -> list[dict[str, Any]]:
    raw = srt_path.read_text(encoding="utf-8", errors="replace")
    blocks = re.split(r"\r?\n\s*\r?\n", raw.strip())
    raw_cues: list[dict[str, Any]] = []

    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        time_idx = -1
        m = None
        for i, ln in enumerate(lines[:3]):
            m = SRT_TIME_RE.search(ln)
            if m:
                time_idx = i
                break
        if m is None or time_idx < 0:
            continue

        start_s = parse_srt_time(*m.groups()[:4])
        end_s = parse_srt_time(*m.groups()[4:])
        if end_s - start_s <= 0.04:
            # Skip YouTube 10ms VTT rollup transition frames
            continue

        cleaned_lines = [clean_caption_line(ln) for ln in lines[time_idx + 1 :]]
        cleaned_lines = [ln for ln in cleaned_lines if ln]
        if not cleaned_lines:
            continue

        text = " ".join(cleaned_lines)
        raw_cues.append({"start": round(start_s, 3), "end": round(end_s, 3), "text": text})

    raw_cues.sort(key=lambda c: (c["start"], c["end"]))

    # De-duplicate rolling words while preserving accurate speech intervals
    deduped: list[dict[str, Any]] = []
    recent_words: list[str] = []

    for idx, cue in enumerate(raw_cues):
        start_s = cue["start"]
        end_s = cue["end"]
        # Clamp overlapping end time against next cue start so speech coverage isn't double-counted
        if idx + 1 < len(raw_cues) and raw_cues[idx + 1]["start"] < end_s:
            end_s = max(start_s + 0.05, raw_cues[idx + 1]["start"])

        words = cue["text"].split()
        novel_words = remove_rolling_overlap(recent_words, words)
        if not novel_words:
            continue

        recent_words = (recent_words + novel_words)[-30:]
        novel_text = " ".join(novel_words)
        deduped.append(
            {
                "start": round(start_s, 3),
                "end": round(end_s, 3),
                "text": novel_text,
                "word_count": len(novel_words),
            }
        )

    return deduped


def transcribe_fallback_whisper(video_path: Path) -> tuple[list[dict[str, Any]], str]:
    """Fallback to faster-whisper ONLY when no YouTube English .srt exists."""
    global _WHISPER_MODEL
    from faster_whisper import WhisperModel

    print(f"    [whisper-fallback] No YouTube .srt for {video_path.name}; transcribing with faster-whisper...", flush=True)
    with tempfile.TemporaryDirectory(prefix="reference_whisper_") as tmp_dir:
        wav_p = Path(tmp_dir) / "audio.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(video_path),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                "-y",
                str(wav_p),
            ],
            check=True,
        )
        with _WHISPER_LOCK:
            if _WHISPER_MODEL is None:
                try:
                    _WHISPER_MODEL = WhisperModel("small", device="cuda", compute_type="float16")
                except Exception:
                    _WHISPER_MODEL = WhisperModel("small", device="cpu", compute_type="int8")

            segs_iter, _ = _WHISPER_MODEL.transcribe(
                str(wav_p),
                language="en",
                beam_size=5,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 400},
                condition_on_previous_text=False,
            )
            segs = list(segs_iter)

        cues: list[dict[str, Any]] = []
        srt_out_lines: list[str] = []
        for idx, s in enumerate(segs, start=1):
            txt = clean_caption_line(s.text or "")
            if not txt or getattr(s, "no_speech_prob", 0.0) > 0.72:
                continue
            words = txt.split()
            cues.append(
                {
                    "start": round(float(s.start), 3),
                    "end": round(float(s.end), 3),
                    "text": txt,
                    "word_count": len(words),
                }
            )
            srt_out_lines.append(
                f"{idx}\n{_sec_to_srt(float(s.start))} --> {_sec_to_srt(float(s.end))}\n{txt}\n"
            )

        fallback_srt = video_path.with_suffix(".whisper.en.srt")
        fallback_srt.write_text("\n".join(srt_out_lines), encoding="utf-8")
        return cues, "faster_whisper_fallback"


def _sec_to_srt(sec: float) -> str:
    ms_all = max(0, int(round(sec * 1000)))
    h, rem = divmod(ms_all, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def analyze_narration_and_breathing_room(
    cues: list[dict[str, Any]],
    duration_sec: float,
    transcript_source: str,
) -> dict[str, Any]:
    if duration_sec <= 0:
        duration_sec = 1.0

    # Merge contiguous/slightly touching speech intervals (bridging micro-pauses < 0.25s within normal speech flow)
    intervals: list[list[float]] = []
    for c in cues:
        s = max(0.0, min(duration_sec, c["start"]))
        e = max(s, min(duration_sec, c["end"]))
        if e <= s:
            continue
        if not intervals or s - intervals[-1][1] > 0.25:
            intervals.append([s, e])
        else:
            intervals[-1][1] = max(intervals[-1][1], e)

    spoken_sec = sum(e - s for s, e in intervals)
    spoken_sec = min(duration_sec, spoken_sec)
    silence_sec = max(0.0, duration_sec - spoken_sec)
    breathing_room_pct = round(100.0 * silence_sec / duration_sec, 2)

    # All non-speech / breathing room gaps >= 3.0 seconds
    gaps_ge_3s: list[dict[str, Any]] = []
    cursor = 0.0
    for s, e in intervals:
        if s - cursor >= 3.0:
            gaps_ge_3s.append(
                {
                    "start_sec": round(cursor, 2),
                    "end_sec": round(s, 2),
                    "start_mmss": format_mmss(cursor),
                    "end_mmss": format_mmss(s),
                    "duration_sec": round(s - cursor, 2),
                }
            )
        cursor = max(cursor, e)
    if duration_sec - cursor >= 3.0:
        gaps_ge_3s.append(
            {
                "start_sec": round(cursor, 2),
                "end_sec": round(duration_sec, 2),
                "start_mmss": format_mmss(cursor),
                "end_mmss": format_mmss(duration_sec),
                "duration_sec": round(duration_sec - cursor, 2),
            }
        )

    total_words = sum(c["word_count"] for c in cues)
    overall_wpm = round(total_words / (duration_sec / 60.0), 1)
    active_speaking_wpm = round(total_words / max(spoken_sec / 60.0, 0.05), 1) if total_words > 0 else 0.0

    # Group into spoken sentences / beats: split on terminal punctuation (.?!) OR pause gap >= 0.85s
    beats: list[int] = []
    curr_beat_words = 0
    prev_end: float | None = None

    for c in cues:
        if prev_end is not None and (c["start"] - prev_end) >= 0.85 and curr_beat_words > 0:
            beats.append(curr_beat_words)
            curr_beat_words = 0

        parts = re.split(r"(?<=[.?!])\s+", c["text"].strip())
        for p_i, part in enumerate(parts):
            wc = len(part.split())
            if wc == 0:
                continue
            curr_beat_words += wc
            if re.search(r"[.?!][\"']?$", part.strip()) or p_i < len(parts) - 1:
                beats.append(curr_beat_words)
                curr_beat_words = 0
        prev_end = c["end"]

    if curr_beat_words > 0:
        beats.append(curr_beat_words)

    avg_words_per_beat = round(float(np.mean(beats)), 2) if beats else 0.0
    median_words_per_beat = round(float(np.median(beats)), 2) if beats else 0.0

    def extract_window_text(w_start: float, w_end: float) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for c in cues:
            if c["end"] > w_start and c["start"] < w_end:
                out.append(
                    {
                        "time": format_mmss(c["start"]),
                        "start_sec": c["start"],
                        "text": c["text"],
                    }
                )
        return out

    cold_open_45s = extract_window_text(0.0, min(45.0, duration_sec))
    mid_center = duration_sec * 0.50
    mid_pivot = extract_window_text(max(45.0, mid_center - 35.0), min(duration_sec, mid_center + 35.0))
    act3_turn = extract_window_text(max(45.0, duration_sec * 0.72 - 20.0), min(duration_sec, duration_sec * 0.72 + 25.0))
    outro_45s = extract_window_text(max(0.0, duration_sec - 45.0), duration_sec)

    return {
        "transcript_source": transcript_source,
        "total_words": total_words,
        "spoken_duration_sec": round(spoken_sec, 2),
        "silence_duration_sec": round(silence_sec, 2),
        "breathing_room_silence_pct": breathing_room_pct,
        "overall_wpm": overall_wpm,
        "active_speaking_wpm": active_speaking_wpm,
        "spoken_beats_count": len(beats),
        "avg_words_per_sentence_or_beat": avg_words_per_beat,
        "median_words_per_sentence_or_beat": median_words_per_beat,
        "gaps_ge_3s_count": len(gaps_ge_3s),
        "longest_gap_sec": round(max((g["duration_sec"] for g in gaps_ge_3s), default=0.0), 2),
        "gaps_ge_3s": gaps_ge_3s,
        "excerpts": {
            "cold_open_first_45s": cold_open_45s,
            "mid_video_pivot": mid_pivot,
            "late_act_turn": act3_turn,
            "outro_last_45s": outro_45s,
        },
    }


# ---------------------------------------------------------------------------
# Frame Sampling & Contact Sheet Builder (3x3 Group 1, 3x4 Group 2)
# ---------------------------------------------------------------------------


def extract_frames_bgr(video_path: Path, duration_sec: float, count: int) -> list[tuple[float, np.ndarray]]:
    """Extract evenly spaced BGR frames via fast FFmpeg seek."""
    frames: list[tuple[float, np.ndarray]] = []
    max_seek = max(0.0, duration_sec - 0.25)
    timestamps = [round(min(max_seek, duration_sec * (i + 0.5) / count), 3) for i in range(count)]

    with tempfile.TemporaryDirectory(prefix="reference_frames_") as tmp_dir:
        for idx, ts in enumerate(timestamps):
            out_jpg = Path(tmp_dir) / f"f_{idx:02d}.jpg"
            cmd = [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-ss",
                f"{ts:.3f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-q:v",
                "2",
                "-y",
                str(out_jpg),
            ]
            subprocess.run(cmd, capture_output=True)
            if out_jpg.exists() and out_jpg.stat().st_size > 0:
                img = cv2.imread(str(out_jpg), cv2.IMREAD_COLOR)
                if img is not None:
                    frames.append((ts, img))
    return frames


def build_contact_sheet(
    frames: list[tuple[float, np.ndarray]],
    cols: int,
    rows: int,
    header_title: str,
    header_subtitle: str,
    out_path: Path,
    total_width: int = 1280,
) -> None:
    """Create a 1280px-wide cinema contact sheet with timestamp pills."""
    pad = 8
    header_h = 54
    tile_w = (total_width - pad * (cols + 1)) // cols
    # Default 16:9 tile aspect
    if frames:
        h0, w0 = frames[0][1].shape[:2]
        aspect = (h0 / w0) if w0 > 0 else (9.0 / 16.0)
    else:
        aspect = 9.0 / 16.0
    tile_h = max(120, int(round(tile_w * aspect)))
    total_height = header_h + pad + rows * (tile_h + pad)

    sheet = Image.new("RGB", (total_width, total_height), (16, 16, 18))
    draw = ImageDraw.Draw(sheet)
    font_title = ImageFont.load_default()

    draw.text((pad + 4, 10), header_title[:115], fill=(242, 242, 240), font=font_title)
    draw.text((pad + 4, 30), header_subtitle[:135], fill=(168, 172, 180), font=font_title)

    n_slots = cols * rows
    for slot in range(min(n_slots, len(frames))):
        ts, bgr = frames[slot]
        r_idx = slot // cols
        c_idx = slot % cols
        x0 = pad + c_idx * (tile_w + pad)
        y0 = header_h + pad + r_idx * (tile_h + pad)

        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        pil_img.thumbnail((tile_w, tile_h), Image.Resampling.LANCZOS)

        tile_canvas = Image.new("RGB", (tile_w, tile_h), (8, 8, 10))
        ox = (tile_w - pil_img.width) // 2
        oy = (tile_h - pil_img.height) // 2
        tile_canvas.paste(pil_img, (ox, oy))
        sheet.paste(tile_canvas, (x0, y0))

        label = format_mmss(ts)
        draw.rectangle([x0 + 6, y0 + tile_h - 22, x0 + 52, y0 + tile_h - 6], fill=(12, 12, 14))
        draw.text((x0 + 11, y0 + tile_h - 19), label, fill=(238, 238, 235), font=font_title)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(out_path), format="JPEG", quality=88, optimize=True)


# ---------------------------------------------------------------------------
# Group 2: Quantitative Color & Tonal Zone Profile (OpenCV + NumPy)
# ---------------------------------------------------------------------------


def describe_rgb_cast(offset_rgb: list[float]) -> str:
    r_off, g_off, b_off = offset_rgb
    spread = max(offset_rgb) - min(offset_rgb)
    if spread < 2.2:
        return "neutral"
    parts: list[str] = []
    if r_off >= 2.0 and b_off <= -1.5:
        parts.append("warm-amber")
    elif b_off >= 2.0 and r_off <= -1.5:
        parts.append("cool-blue/teal")
    elif r_off >= 2.0 and g_off >= 1.5 and b_off < -2.0:
        parts.append("golden-warm")
    elif g_off >= 2.0 and r_off < 0:
        parts.append("cyan-green")
    elif r_off >= 2.0 and b_off >= 1.5 and g_off < -1.5:
        parts.append("magenta-warm")
    else:
        dom_idx = int(np.argmax(np.abs(offset_rgb)))
        names = ["R", "G", "B"]
        sign = "+" if offset_rgb[dom_idx] > 0 else "-"
        parts.append(f"{sign}{names[dom_idx]}-shifted")
    return f"{parts[0]} (dR={r_off:+.1f}, dG={g_off:+.1f}, dB={b_off:+.1f})"


def compute_color_profile(frames: list[tuple[float, np.ndarray]]) -> dict[str, Any]:
    """
    Compute quantitative color profile across 15 evenly spaced frames:
    - Median luminance, shadow floor (p5), highlight ceiling (p95), contrast ratio
    - Average saturation & RGB color cast in Shadows (0-25%), Midtones (25-75%), Highlights (75-100%)
    """
    if not frames:
        return {}

    sampled_rgb: list[np.ndarray] = []
    sampled_sat: list[np.ndarray] = []

    for _, bgr in frames:
        # Resize to 640px wide for fast, consistent statistical sampling (~230k pixels/frame -> 3.4M pixels/video)
        h, w = bgr.shape[:2]
        if w > 640:
            new_h = max(36, int(round(h * 640.0 / w)))
            small = cv2.resize(bgr, (640, new_h), interpolation=cv2.INTER_AREA)
        else:
            small = bgr

        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB).astype(np.float32)
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
        sat_norm = hsv[:, :, 1] / 255.0  # 0..1

        sampled_rgb.append(rgb.reshape(-1, 3))
        sampled_sat.append(sat_norm.reshape(-1))

    all_rgb = np.vstack(sampled_rgb)  # shape (N, 3) in 0..255
    all_sat = np.concatenate(sampled_sat)  # shape (N,) in 0..1

    # Rec.709 luminance in 0..255 and normalized 0..1
    luma_255 = 0.2126 * all_rgb[:, 0] + 0.7152 * all_rgb[:, 1] + 0.0722 * all_rgb[:, 2]
    luma_norm = luma_255 / 255.0

    med_luma_255 = float(np.median(luma_255))
    mean_luma_255 = float(np.mean(luma_255))
    std_luma_255 = float(np.std(luma_255))
    p05_255 = float(np.percentile(luma_255, 5))
    p95_255 = float(np.percentile(luma_255, 95))

    # Contrast ratios: stabilized display luminance ratio ((p95 + 5% offset) / (p05 + 5% offset)) + direct p95/max(p05,1)
    stabilized_contrast_ratio = (p95_255 + 12.75) / (p05_255 + 12.75)
    raw_p95_p05_ratio = p95_255 / max(p05_255, 1.0)

    def analyze_zone(mask: np.ndarray) -> dict[str, Any]:
        count = int(np.sum(mask))
        share_pct = round(100.0 * count / len(luma_norm), 2)
        if count == 0:
            return {
                "pixel_share_pct": 0.0,
                "avg_saturation_pct": 0.0,
                "mean_rgb_0_255": [0.0, 0.0, 0.0],
                "rgb_cast_offset": [0.0, 0.0, 0.0],
                "cast_summary": "empty",
            }
        zone_rgb = np.mean(all_rgb[mask], axis=0)
        zone_gray = float(np.mean(zone_rgb))
        cast_offset = [round(float(zone_rgb[i] - zone_gray), 2) for i in range(3)]
        zone_sat_pct = round(float(np.mean(all_sat[mask]) * 100.0), 2)
        return {
            "pixel_share_pct": share_pct,
            "avg_saturation_pct": zone_sat_pct,
            "mean_rgb_0_255": [round(float(v), 2) for v in zone_rgb],
            "rgb_cast_offset": cast_offset,
            "cast_summary": describe_rgb_cast(cast_offset),
        }

    shadows_mask = luma_norm < 0.25
    midtones_mask = (luma_norm >= 0.25) & (luma_norm < 0.75)
    highlights_mask = luma_norm >= 0.75

    return {
        "frames_sampled": len(frames),
        "median_luminance_0_255": round(med_luma_255, 2),
        "median_luminance_pct": round(100.0 * med_luma_255 / 255.0, 2),
        "mean_luminance_0_255": round(mean_luma_255, 2),
        "rms_contrast_std_0_255": round(std_luma_255, 2),
        "shadow_floor_p05_0_255": round(p05_255, 2),
        "shadow_floor_p05_pct": round(100.0 * p05_255 / 255.0, 2),
        "highlight_ceiling_p95_0_255": round(p95_255, 2),
        "highlight_ceiling_p95_pct": round(100.0 * p95_255 / 255.0, 2),
        "dynamic_range_p95_minus_p05": round(p95_255 - p05_255, 2),
        "contrast_ratio_stabilized": round(stabilized_contrast_ratio, 2),
        "contrast_ratio_p95_over_p05": round(raw_p95_p05_ratio, 2),
        "overall_avg_saturation_pct": round(float(np.mean(all_sat) * 100.0), 2),
        "tonal_zones": {
            "shadows_0_25": analyze_zone(shadows_mask),
            "midtones_25_75": analyze_zone(midtones_mask),
            "highlights_75_100": analyze_zone(highlights_mask),
        },
    }


# ---------------------------------------------------------------------------
# Group Processors & Digest Writer
# ---------------------------------------------------------------------------


def write_group1_transcripts_digest(group1_items: list[dict[str, Any]], out_md: Path) -> None:
    lines: list[str] = [
        "# Group 1 — Story, Cold Open Hooks & Breathing Room Transcript Digest",
        "",
        f"Generated: `{dt.datetime.now(dt.timezone.utc).isoformat()}`",
        "",
    ]

    for idx, item in enumerate(group1_items, start=1):
        meta = item["metadata"]
        pacing = item["pacing_metrics"]
        narr = item["narration_metrics"]
        ex = narr["excerpts"]

        lines.extend(
            [
                f"## {idx}. {meta['title']} (`{meta['video_id']}`)",
                "",
                f"- **Channel:** {meta['uploader']} | **Runtime:** `{format_mmss(meta['duration_sec'])}` (`{meta['duration_sec']:.1f}s`)",
                f"- **ASL (Cold Open 0–30s / Body / Outro):** `{pacing['cold_open_first_30s']['asl_sec']}s` / `{pacing['body_middle']['asl_sec']}s` / `{pacing['outro_last_45s']['asl_sec']}s` (Overall ASL: `{pacing['overall_asl_sec']}s`, `{pacing['cuts_per_minute']}` cuts/min)",
                f"- **WPM (Overall / Active Speaking):** `{narr['overall_wpm']}` / `{narr['active_speaking_wpm']}` WPM",
                f"- **Silence / Breathing Room:** **`{narr['breathing_room_silence_pct']}%`** (`{narr['silence_duration_sec']}s` silent/music holds; `{narr['gaps_ge_3s_count']}` gaps >= 3s; longest `{narr['longest_gap_sec']}s`)",
                f"- **Avg Words per Spoken Sentence/Beat:** `{narr['avg_words_per_sentence_or_beat']}` words (median `{narr['median_words_per_sentence_or_beat']}`)",
                "",
                "### A. Cold Open Hook (`0:00 – 0:45`)",
                "",
            ]
        )

        if ex["cold_open_first_45s"]:
            for c in ex["cold_open_first_45s"]:
                lines.append(f"- `[{c['time']}]` {c['text']}")
        else:
            lines.append("- *(Pure visual/ambient cold open — zero spoken words in first 45s)*")

        lines.extend(["", "### B. Mid-Video Pivot Lines (~50% & ~72% Structural Turns)", ""])
        if ex["mid_video_pivot"]:
            lines.append("**Midpoint Pivot:**")
            for c in ex["mid_video_pivot"]:
                lines.append(f"- `[{c['time']}]` {c['text']}")
        if ex["late_act_turn"]:
            lines.append("")
            lines.append("**Late-Act Turn (~72%):**")
            for c in ex["late_act_turn"]:
                lines.append(f"- `[{c['time']}]` {c['text']}")
        if not ex["mid_video_pivot"] and not ex["late_act_turn"]:
            lines.append("- *(No spoken lines in midpoint pivot windows)*")

        lines.extend(["", "### C. Outro (`Last 45 Seconds`)", ""])
        if ex["outro_last_45s"]:
            for c in ex["outro_last_45s"]:
                lines.append(f"- `[{c['time']}]` {c['text']}")
        else:
            lines.append("- *(Pure silent/musical outro — zero spoken words in final 45s)*")

        lines.extend(["", "---", ""])

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines), encoding="utf-8")


def analyze_group1_video(video_path: Path, root: Path, sheets_dir: Path) -> dict[str, Any]:
    print(f"[group1] Analyzing pacing & narration: {video_path.name} ...", flush=True)
    meta = probe_video_meta(video_path)
    pacing = detect_scene_cuts(video_path, meta["duration_sec"], threshold=0.32)

    srt_path = choose_best_srt(video_path)
    cues: list[dict[str, Any]] = []
    source_label = "none"
    if srt_path is not None:
        cues = parse_and_dedupe_srt(srt_path)
        source_label = f"youtube_srt ({srt_path.name})"
    if not cues and meta["has_audio"]:
        cues, source_label = transcribe_fallback_whisper(video_path)

    narration = analyze_narration_and_breathing_room(cues, meta["duration_sec"], source_label)

    frames_9 = extract_frames_bgr(video_path, meta["duration_sec"], count=9)
    sheet_path = sheets_dir / f"{video_path.stem}_3x3.jpg"
    subtitle = (
        f"Runtime {format_mmss(meta['duration_sec'])} | Cold ASL {pacing['cold_open_first_30s']['asl_sec']}s | "
        f"Body ASL {pacing['body_middle']['asl_sec']}s | WPM {narration['overall_wpm']} | "
        f"Breathing Room {narration['breathing_room_silence_pct']}%"
    )
    build_contact_sheet(
        frames=frames_9,
        cols=3,
        rows=3,
        header_title=f"{meta['title']} ({meta['uploader']})",
        header_subtitle=subtitle,
        out_path=sheet_path,
        total_width=1280,
    )
    print(
        f"[group1] Done: {video_path.name} | cuts={pacing['total_cuts']} | "
        f"Cold/Body/Outro ASL={pacing['cold_open_first_30s']['asl_sec']}s/"
        f"{pacing['body_middle']['asl_sec']}s/{pacing['outro_last_45s']['asl_sec']}s | "
        f"WPM={narration['overall_wpm']} | Breathing={narration['breathing_room_silence_pct']}%",
        flush=True,
    )

    return {
        "file": video_path.relative_to(root).as_posix(),
        "contact_sheet": sheet_path.relative_to(root).as_posix(),
        "metadata": meta,
        "pacing_metrics": pacing,
        "narration_metrics": {k: v for k, v in narration.items() if k != "excerpts"},
        "excerpts_preview": {
            "cold_open_lines": len(narration["excerpts"]["cold_open_first_45s"]),
            "outro_lines": len(narration["excerpts"]["outro_last_45s"]),
        },
        "_full_narration": narration,
    }


def analyze_group2_video(video_path: Path, root: Path, sheets_dir: Path) -> dict[str, Any]:
    print(f"[group2] Analyzing color & framing: {video_path.name} ...", flush=True)
    meta = probe_video_meta(video_path)
    frames_15 = extract_frames_bgr(video_path, meta["duration_sec"], count=15)
    color_stats = compute_color_profile(frames_15)

    # Pick 12 evenly distributed frames out of the 15 (or extract 12 directly) for the 3x4 sheet
    if len(frames_15) >= 12:
        idxs = [int(round(i * (len(frames_15) - 1) / 11.0)) for i in range(12)]
        frames_12 = [frames_15[i] for i in idxs]
    else:
        frames_12 = frames_15

    sheet_path = sheets_dir / f"{video_path.stem}_3x4.jpg"
    tz = color_stats.get("tonal_zones") or {}
    sh_cast = (tz.get("shadows_0_25") or {}).get("cast_summary", "n/a")
    hi_cast = (tz.get("highlights_75_100") or {}).get("cast_summary", "n/a")
    subtitle = (
        f"Med Luma {color_stats.get('median_luminance_0_255')} | Floor p05 {color_stats.get('shadow_floor_p05_0_255')} | "
        f"Ceil p95 {color_stats.get('highlight_ceiling_p95_0_255')} | Sat {color_stats.get('overall_avg_saturation_pct')}% | "
        f"Sh: {sh_cast} | Hi: {hi_cast}"
    )
    build_contact_sheet(
        frames=frames_12,
        cols=3,
        rows=4,
        header_title=f"{meta['title']} ({meta['uploader']})",
        header_subtitle=subtitle,
        out_path=sheet_path,
        total_width=1280,
    )

    return {
        "file": video_path.relative_to(root).as_posix(),
        "contact_sheet": sheet_path.relative_to(root).as_posix(),
        "metadata": meta,
        "color_profile": color_stats,
    }


def list_videos(folder: Path) -> list[Path]:
    if not folder.exists():
        return []
    vids = [
        p
        for p in folder.iterdir()
        if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in VIDEO_EXTENSIONS
    ]
    vids.sort(key=lambda p: p.name.lower())
    return vids


def compute_aggregate_summary(
    g1: list[dict[str, Any]],
    g2: list[dict[str, Any]],
    g3: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    def safe_med(vals: list[float | None]) -> float | None:
        clean = [float(v) for v in vals if v is not None]
        return round(float(np.median(clean)), 2) if clean else None

    def safe_mean(vals: list[float | None]) -> float | None:
        clean = [float(v) for v in vals if v is not None]
        return round(float(np.mean(clean)), 2) if clean else None

    def summarize_story_group(items: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "videos_analyzed": len(items),
            "median_cold_open_30s_asl_sec": safe_med([x["pacing_metrics"]["cold_open_first_30s"]["asl_sec"] for x in items]),
            "median_body_asl_sec": safe_med([x["pacing_metrics"]["body_middle"]["asl_sec"] for x in items]),
            "median_outro_45s_asl_sec": safe_med([x["pacing_metrics"]["outro_last_45s"]["asl_sec"] for x in items]),
            "median_overall_asl_sec": safe_med([x["pacing_metrics"]["overall_asl_sec"] for x in items]),
            "median_overall_wpm": safe_med([x["narration_metrics"]["overall_wpm"] for x in items]),
            "median_active_speaking_wpm": safe_med([x["narration_metrics"]["active_speaking_wpm"] for x in items]),
            "median_breathing_room_silence_pct": safe_med([x["narration_metrics"]["breathing_room_silence_pct"] for x in items]),
            "mean_breathing_room_silence_pct": safe_mean([x["narration_metrics"]["breathing_room_silence_pct"] for x in items]),
            "median_words_per_beat": safe_med([x["narration_metrics"]["avg_words_per_sentence_or_beat"] for x in items]),
        }

    g1_summary = summarize_story_group(g1)

    g2_summary = {
        "videos_analyzed": len(g2),
        "median_luma_0_255": safe_med([x["color_profile"].get("median_luminance_0_255") for x in g2]),
        "median_shadow_floor_p05_0_255": safe_med([x["color_profile"].get("shadow_floor_p05_0_255") for x in g2]),
        "median_highlight_ceiling_p95_0_255": safe_med([x["color_profile"].get("highlight_ceiling_p95_0_255") for x in g2]),
        "median_contrast_ratio_stabilized": safe_med([x["color_profile"].get("contrast_ratio_stabilized") for x in g2]),
        "median_overall_saturation_pct": safe_med([x["color_profile"].get("overall_avg_saturation_pct") for x in g2]),
        "mean_shadow_rgb_cast_offset": [
            safe_mean([x["color_profile"]["tonal_zones"]["shadows_0_25"]["rgb_cast_offset"][c] for x in g2 if x["color_profile"]])
            for c in range(3)
        ],
        "mean_midtone_rgb_cast_offset": [
            safe_mean([x["color_profile"]["tonal_zones"]["midtones_25_75"]["rgb_cast_offset"][c] for x in g2 if x["color_profile"]])
            for c in range(3)
        ],
        "mean_highlight_rgb_cast_offset": [
            safe_mean([x["color_profile"]["tonal_zones"]["highlights_75_100"]["rgb_cast_offset"][c] for x in g2 if x["color_profile"]])
            for c in range(3)
        ],
    }

    out = {
        "group1_story_pacing_aggregate": g1_summary,
        "group2_color_framing_aggregate": g2_summary,
    }
    if g3:
        out["group3_editorial_editorial_aggregate"] = summarize_story_group(g3)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="analyze_reference_videos.py",
        description="Analyze Group 1 (story/pacing), Group 2 (color/framing), and Group 3 (editorial) reference videos into work/reference_analysis/.",
    )
    parser.add_argument("--group1-dir", default="reference_videos/story_pacing")
    parser.add_argument("--group2-dir", default="reference_videos/color_framing")
    parser.add_argument("--group3-dir", default="reference_videos/editorial_explainers")
    parser.add_argument("--only-group3", action="store_true", help="Only analyze Group 3 and merge into existing reference_metrics.json.")
    parser.add_argument("--out-dir", default="work/reference_analysis")
    parser.add_argument("--workers", type=int, default=3, help="Parallel worker threads (default: 3).")
    args = parser.parse_args()

    root = find_project_root()
    g1_dir = (root / args.group1_dir).resolve()
    g2_dir = (root / args.group2_dir).resolve()
    g3_dir = (root / args.group3_dir).resolve()
    out_dir = (root / args.out_dir).resolve()
    sheets_g1 = out_dir / "sheets_group1"
    sheets_g2 = out_dir / "sheets_group2"
    sheets_g3 = out_dir / "sheets_group3"
    sheets_g1.mkdir(parents=True, exist_ok=True)
    sheets_g2.mkdir(parents=True, exist_ok=True)
    sheets_g3.mkdir(parents=True, exist_ok=True)

    metrics_path = out_dir / "reference_metrics.json"
    existing_payload: dict[str, Any] = {}
    if args.only_group3 and metrics_path.exists():
        existing_payload = json.loads(metrics_path.read_text(encoding="utf-8"))

    if args.only_group3 and existing_payload:
        g1_ordered = existing_payload.get("group1_story_pacing") or []
        g2_ordered = existing_payload.get("group2_color_framing") or []
        print(f"[merge] Reusing {len(g1_ordered)} Group 1 & {len(g2_ordered)} Group 2 entries from {metrics_path.name}", flush=True)
    else:
        g1_videos = list_videos(g1_dir)
        g2_videos = list_videos(g2_dir)
        print(f"[start] Found {len(g1_videos)} Group 1 video(s) and {len(g2_videos)} Group 2 video(s).", flush=True)

        g1_results_map: dict[str, dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            fut_map = {pool.submit(analyze_group1_video, vp, root, sheets_g1): vp for vp in g1_videos}
            for fut in as_completed(fut_map):
                vp = fut_map[fut]
                g1_results_map[vp.name] = fut.result()

        g1_ordered = [g1_results_map[vp.name] for vp in g1_videos if vp.name in g1_results_map]

        digest_items = [
            {
                "metadata": item["metadata"],
                "pacing_metrics": item["pacing_metrics"],
                "narration_metrics": item["_full_narration"],
            }
            for item in g1_ordered
        ]
        digest_path = out_dir / "group1_transcripts_digest.md"
        write_group1_transcripts_digest(digest_items, digest_path)
        for item in g1_ordered:
            item.pop("_full_narration", None)

        g2_results_map: dict[str, dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            fut_map = {pool.submit(analyze_group2_video, vp, root, sheets_g2): vp for vp in g2_videos}
            for fut in as_completed(fut_map):
                vp = fut_map[fut]
                g2_results_map[vp.name] = fut.result()

        g2_ordered = [g2_results_map[vp.name] for vp in g2_videos if vp.name in g2_results_map]

    # Optional Group 3 (Editorial)
    g3_videos = list_videos(g3_dir)
    g3_ordered: list[dict[str, Any]] = []
    if g3_videos:
        print(f"[group3] Analyzing {len(g3_videos)} editorial reference video(s)...", flush=True)
        g3_results_map: dict[str, dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            fut_map = {pool.submit(analyze_group1_video, vp, root, sheets_g3): vp for vp in g3_videos}
            for fut in as_completed(fut_map):
                vp = fut_map[fut]
                g3_results_map[vp.name] = fut.result()

        g3_ordered = [g3_results_map[vp.name] for vp in g3_videos if vp.name in g3_results_map]
        g3_digest_items = [
            {
                "metadata": item["metadata"],
                "pacing_metrics": item["pacing_metrics"],
                "narration_metrics": item["_full_narration"],
            }
            for item in g3_ordered
        ]
        g3_digest_path = out_dir / "group3_editorial_transcripts_digest.md"
        write_group1_transcripts_digest(g3_digest_items, g3_digest_path)
        for item in g3_ordered:
            item.pop("_full_narration", None)

    aggregates = compute_aggregate_summary(g1_ordered, g2_ordered, g3_ordered if g3_ordered else None)
    master_payload: dict[str, Any] = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "aggregates": aggregates,
        "group1_story_pacing": g1_ordered,
        "group2_color_framing": g2_ordered,
    }
    if g3_ordered:
        master_payload["group3_editorial_editorial"] = g3_ordered

    metrics_path.write_text(json.dumps(master_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== REFERENCE DNA EXTRACTION COMPLETE ===", flush=True)
    print(f"  Group 1 total: {len(g1_ordered)} | Group 2 total: {len(g2_ordered)} | Group 3 (editorial) total: {len(g3_ordered)}", flush=True)
    print(f"  Master JSON:   {metrics_path.relative_to(root)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
