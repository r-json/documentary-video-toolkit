#!/usr/bin/env python3
"""
inspect_footage.py — Phase 1 Ingest, Visual Keyframe & Dialogue Inspector
for the Autonomous Documentary Film Editing System (footage-editing).

Features:
- Recursively scans target folder for .mp4, .mov, .mkv, .m4v, .webm, .avi (case-insensitive)
- Extracts technical metadata via ffprobe (resolution, rotation-aware display size, fps,
  duration, creation_time, HDR transfer info, audio presence)
- Extracts 3–5 evenly spaced keyframes per clip (640px wide JPEG) into work/frames/<clip_id>/
- Transcribes real human dialogue with timestamps via faster-whisper (with VAD anti-hallucination,
  16kHz mono WAV pre-extraction, RMS silence gate, and graceful fallback)
- Incremental caching so 30GB+ libraries can resume without re-processing unchanged clips
- Optional --download-reference <URL> helper using yt-dlp (720p MP4 into ./reference)
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from array import array
from pathlib import Path
from typing import Any

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".m4v", ".webm", ".avi"}

# Common Whisper silence hallucinations when fed ambient wind/street noise
WHISPER_HALLUCINATION_PHRASES = {
    "thank you for watching",
    "thanks for watching",
    "thank you for watching!",
    "thanks for watching!",
    "please subscribe",
    "like and subscribe",
    "subtitles by",
    "amara.org",
    "you",
    "...",
}


def find_project_root() -> Path:
    """Resolve project root relative to script location or CWD."""
    cwd = Path.cwd().resolve()
    script_root = Path(__file__).resolve().parents[4]
    if (cwd / "raw_clips").exists() or (cwd / ".agents").exists():
        return cwd
    if (script_root / "raw_clips").exists() or (script_root / ".agents").exists():
        return script_root
    return cwd


def rel_posix(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def slugify_clip_id(index: int, rel_path: str) -> str:
    stem = Path(rel_path).stem.lower()
    clean = re.sub(r"[^a-z0-9]+", "_", stem).strip("_")[:28] or "clip"
    digest = hashlib.sha1(rel_path.encode("utf-8")).hexdigest()[:6]
    return f"clip_{index:03d}_{clean}_{digest}"


def parse_frame_rate(rate_str: str | None) -> float:
    if not rate_str or rate_str in ("0/0", "N/A"):
        return 0.0
    if "/" in rate_str:
        num_s, den_s = rate_str.split("/", 1)
        try:
            num, den = float(num_s), float(den_s)
            return round(num / den, 3) if den != 0 else 0.0
        except ValueError:
            return 0.0
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return 0.0


def extract_rotation(video_stream: dict[str, Any]) -> int:
    tags = video_stream.get("tags") or {}
    if "rotate" in tags:
        try:
            return int(float(tags["rotate"])) % 360
        except (ValueError, TypeError):
            pass
    for sd in video_stream.get("side_data_list") or []:
        if "rotation" in sd:
            try:
                return int(round(float(sd["rotation"]))) % 360
            except (ValueError, TypeError):
                pass
    return 0


def extract_creation_time(probe_data: dict[str, Any], file_path: Path) -> tuple[str, str]:
    fmt_tags = (probe_data.get("format") or {}).get("tags") or {}
    candidates = [
        fmt_tags.get("com.apple.quicktime.creationdate"),
        fmt_tags.get("creation_time"),
        fmt_tags.get("DATE_RECORDED"),
    ]
    for stream in probe_data.get("streams") or []:
        st_tags = stream.get("tags") or {}
        candidates.append(st_tags.get("creation_time"))

    for val in candidates:
        if val and str(val).strip():
            return str(val).strip(), "metadata"

    mtime = dt.datetime.fromtimestamp(file_path.stat().st_mtime, tz=dt.timezone.utc)
    return mtime.isoformat(), "filesystem_mtime"


def probe_video(file_path: Path) -> dict[str, Any]:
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
        raise RuntimeError(f"ffprobe failed for {file_path.name}: {proc.stderr.strip()}")

    data = json.loads(proc.stdout or "{}")
    streams = data.get("streams") or []
    video_stream = next((s for s in streams if s.get("codec_type") == "video" and s.get("disposition", {}).get("attached_pic", 0) == 0), None)
    if video_stream is None:
        video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if video_stream is None:
        raise RuntimeError(f"No video stream found in {file_path.name}")

    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format") or {}

    width = int(video_stream.get("width") or 0)
    height = int(video_stream.get("height") or 0)
    rotation = extract_rotation(video_stream)
    if rotation in (90, 270):
        display_width, display_height = height, width
    else:
        display_width, display_height = width, height

    if display_width > display_height:
        orientation = "landscape"
    elif display_height > display_width:
        orientation = "portrait"
    else:
        orientation = "square"

    fps = parse_frame_rate(video_stream.get("avg_frame_rate")) or parse_frame_rate(video_stream.get("r_frame_rate"))
    duration = 0.0
    for d_cand in (video_stream.get("duration"), fmt.get("duration")):
        if d_cand is not None:
            try:
                duration = round(float(d_cand), 3)
                if duration > 0:
                    break
            except (ValueError, TypeError):
                pass

    creation_time, creation_time_source = extract_creation_time(data, file_path)
    color_transfer = video_stream.get("color_transfer") or "unknown"
    is_hdr = color_transfer in ("arib-std-b67", "smpte2084", "smpte428")

    return {
        "width": width,
        "height": height,
        "rotation": rotation,
        "display_width": display_width,
        "display_height": display_height,
        "orientation": orientation,
        "fps": fps,
        "duration_sec": duration,
        "video_codec": video_stream.get("codec_name") or "unknown",
        "pix_fmt": video_stream.get("pix_fmt") or "unknown",
        "color_transfer": color_transfer,
        "is_hdr": is_hdr,
        "creation_time": creation_time,
        "creation_time_source": creation_time_source,
        "has_audio": audio_stream is not None,
        "audio_codec": (audio_stream or {}).get("codec_name"),
        "audio_sample_rate": int((audio_stream or {}).get("sample_rate") or 0) if audio_stream else 0,
        "audio_channels": int((audio_stream or {}).get("channels") or 0) if audio_stream else 0,
    }


def choose_keyframe_count(duration_sec: float, requested: int) -> int:
    if requested and 3 <= requested <= 5:
        return requested
    if requested and requested > 0:
        return max(3, min(5, requested))
    if duration_sec < 6.0:
        return 3
    if duration_sec <= 20.0:
        return 4
    return 5


def extract_keyframes(
    file_path: Path,
    duration_sec: float,
    frames_dir: Path,
    num_frames: int,
    root: Path,
) -> list[dict[str, Any]]:
    frames_dir.mkdir(parents=True, exist_ok=True)
    # Clean stale frames for this clip
    for old in frames_dir.glob("frame_*.jpg"):
        old.unlink()

    if duration_sec <= 0.05:
        timestamps = [0.0]
    else:
        timestamps = []
        max_seek = max(0.0, duration_sec - 0.12)
        for i in range(num_frames):
            t = duration_sec * (i + 0.5) / num_frames
            timestamps.append(round(min(max_seek, max(0.0, t)), 3))

    extracted: list[dict[str, Any]] = []
    for idx, ts in enumerate(timestamps, start=1):
        out_file = frames_dir / f"frame_{idx:02d}_{ts:.2f}s.jpg"
        attempts = [ts, max(0.0, ts - 0.35), 0.0]
        success = False
        for seek_t in attempts:
            cmd = [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-ss",
                f"{seek_t:.3f}",
                "-i",
                str(file_path),
                "-frames:v",
                "1",
                "-vf",
                "scale=640:-2",
                "-q:v",
                "3",
                "-y",
                str(out_file),
            ]
            subprocess.run(cmd, capture_output=True, text=True)
            if out_file.exists() and out_file.stat().st_size > 0:
                success = True
                extracted.append(
                    {
                        "index": idx,
                        "timestamp_sec": round(seek_t, 3),
                        "path": rel_posix(out_file, root),
                    }
                )
                break
        if not success and out_file.exists():
            out_file.unlink(missing_ok=True)

    return extracted


def compute_wav_rms_db(wav_path: Path) -> float:
    """Compute approximate RMS dBFS of a 16-bit mono WAV to gate out near-silent tracks."""
    try:
        with wave.open(str(wav_path), "rb") as wf:
            n_frames = wf.getnframes()
            if n_frames == 0:
                return -100.0
            sum_sq = 0.0
            total_samples = 0
            chunk_size = 32000
            while True:
                raw = wf.readframes(chunk_size)
                if not raw:
                    break
                samples = array("h")
                samples.frombytes(raw)
                if sys.byteorder != "little":
                    samples.byteswap()
                for s in samples:
                    sum_sq += float(s) * float(s)
                total_samples += len(samples)
            if total_samples == 0 or sum_sq <= 0.0:
                return -100.0
            rms = math.sqrt(sum_sq / total_samples) / 32768.0
            return round(20.0 * math.log10(max(rms, 1e-6)), 2)
    except Exception:
        return -40.0


class WhisperTranscriber:
    """Lazy-loaded faster-whisper wrapper with automatic CUDA->CPU fallback."""

    def __init__(self, model_size: str = "small", device: str = "auto", language: str | None = None):
        self.model_size = model_size
        self.device = device
        self.language = language
        self._model: Any = None
        self._available: bool | None = None
        self._unavailable_reason: str | None = None

    @property
    def available(self) -> bool:
        if self._available is None:
            try:
                import faster_whisper  # noqa: F401
                self._available = True
            except ImportError as exc:
                self._available = False
                self._unavailable_reason = f"faster-whisper not installed ({exc})"
        return self._available

    def _get_model(self) -> Any:
        if self._model is not None:
            return self._model
        from faster_whisper import WhisperModel

        candidates: list[tuple[str, str]] = []
        if self.device == "auto":
            candidates = [("cuda", "float16"), ("cpu", "int8")]
        elif self.device == "cuda":
            candidates = [("cuda", "float16"), ("cpu", "int8")]
        else:
            candidates = [("cpu", "int8")]

        last_err: Exception | None = None
        for dev, compute_type in candidates:
            try:
                print(f"  [whisper] Loading model '{self.model_size}' on {dev} ({compute_type})...", flush=True)
                self._model = WhisperModel(self.model_size, device=dev, compute_type=compute_type)
                return self._model
            except Exception as exc:
                last_err = exc
        raise RuntimeError(f"Failed to load faster-whisper model '{self.model_size}': {last_err}")

    def transcribe_clip(self, file_path: Path, has_audio: bool, duration_sec: float) -> dict[str, Any]:
        if not has_audio:
            return {
                "status": "no_audio_stream",
                "language": None,
                "audio_rms_db": None,
                "has_meaningful_dialogue": False,
                "full_text": "",
                "segments": [],
            }
        if duration_sec < 0.45:
            return {
                "status": "clip_too_short",
                "language": None,
                "audio_rms_db": None,
                "has_meaningful_dialogue": False,
                "full_text": "",
                "segments": [],
            }
        if not self.available:
            return {
                "status": "faster_whisper_unavailable",
                "error": self._unavailable_reason,
                "language": None,
                "audio_rms_db": None,
                "has_meaningful_dialogue": False,
                "full_text": "",
                "segments": [],
            }

        with tempfile.TemporaryDirectory(prefix="docu_whisper_") as tmp_dir:
            wav_path = Path(tmp_dir) / "audio_16k.wav"
            cmd = [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(file_path),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                "-y",
                str(wav_path),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode != 0 or not wav_path.exists():
                return {
                    "status": "audio_extract_failed",
                    "error": proc.stderr.strip()[:240],
                    "language": None,
                    "audio_rms_db": None,
                    "has_meaningful_dialogue": False,
                    "full_text": "",
                    "segments": [],
                }

            rms_db = compute_wav_rms_db(wav_path)
            if rms_db <= -58.0:
                return {
                    "status": "silent_audio",
                    "language": None,
                    "audio_rms_db": rms_db,
                    "has_meaningful_dialogue": False,
                    "full_text": "",
                    "segments": [],
                }

            try:
                model = self._get_model()
                seg_iter, info = model.transcribe(
                    str(wav_path),
                    language=self.language,
                    beam_size=5,
                    vad_filter=True,
                    vad_parameters={"min_silence_duration_ms": 400},
                    condition_on_previous_text=False,
                )
                cleaned_segments: list[dict[str, Any]] = []
                for seg in seg_iter:
                    text = (seg.text or "").strip()
                    if not text:
                        continue
                    no_speech = float(getattr(seg, "no_speech_prob", 0.0) or 0.0)
                    avg_logprob = float(getattr(seg, "avg_logprob", 0.0) or 0.0)
                    norm_lower = text.lower().strip(" .,!?\"'")
                    if no_speech > 0.72:
                        continue
                    if norm_lower in WHISPER_HALLUCINATION_PHRASES and (no_speech > 0.35 or avg_logprob < -0.9):
                        continue
                    cleaned_segments.append(
                        {
                            "start": round(float(seg.start), 2),
                            "end": round(float(seg.end), 2),
                            "text": text,
                            "avg_logprob": round(avg_logprob, 3),
                            "no_speech_prob": round(no_speech, 3),
                        }
                    )

                full_text = " ".join(s["text"] for s in cleaned_segments).strip()
                word_count = len(re.findall(r"\w+", full_text))
                has_meaningful = word_count >= 2 or (word_count == 1 and len(full_text) >= 4)

                return {
                    "status": "ok",
                    "language": getattr(info, "language", None),
                    "language_probability": round(float(getattr(info, "language_probability", 0.0) or 0.0), 3),
                    "audio_rms_db": rms_db,
                    "has_meaningful_dialogue": has_meaningful,
                    "full_text": full_text,
                    "segments": cleaned_segments,
                }
            except Exception as exc:
                return {
                    "status": "transcription_error",
                    "error": str(exc)[:300],
                    "language": None,
                    "audio_rms_db": rms_db,
                    "has_meaningful_dialogue": False,
                    "full_text": "",
                    "segments": [],
                }


def download_reference_videos(urls: list[str], reference_dir: Path) -> list[str]:
    """Download reference YouTube videos at <=720p MP4 into ./reference using yt-dlp."""
    reference_dir.mkdir(parents=True, exist_ok=True)
    downloaded: list[str] = []

    try:
        import yt_dlp
    except ImportError:
        yt_dlp = None  # type: ignore[assignment]

    fmt_selector = (
        "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/"
        "bestvideo[height<=720]+bestaudio/"
        "best[height<=720][ext=mp4]/best[height<=720]"
    )
    outtmpl = str(reference_dir / "%(uploader)s_%(title).70B_[%(id)s].%(ext)s")

    for url in urls:
        print(f"[reference] Downloading reference video (720p): {url}", flush=True)
        if yt_dlp is not None:
            ydl_opts = {
                "format": fmt_selector,
                "outtmpl": outtmpl,
                "merge_output_format": "mp4",
                "restrictfilenames": True,
                "noplaylist": True,
                "quiet": False,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                mp4_candidate = Path(filename).with_suffix(".mp4")
                final_path = mp4_candidate if mp4_candidate.exists() else Path(filename)
                downloaded.append(str(final_path))
        else:
            yt_bin = shutil.which("yt-dlp")
            if not yt_bin:
                raise RuntimeError("yt-dlp is not installed. Run via .venv/bin/python or install yt-dlp.")
            cmd = [
                yt_bin,
                "-f",
                fmt_selector,
                "--merge-output-format",
                "mp4",
                "--restrict-filenames",
                "--no-playlist",
                "-o",
                outtmpl,
                url,
            ]
            subprocess.run(cmd, check=True)
            downloaded.append(url)

    return downloaded


def scan_video_files(folder: Path) -> list[Path]:
    if not folder.exists():
        return []
    files = [
        p
        for p in folder.rglob("*")
        if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in VIDEO_EXTENSIONS
    ]
    files.sort(key=lambda p: p.as_posix().lower())
    return files


def load_cached_clips(manifest_path: Path) -> dict[str, dict[str, Any]]:
    if not manifest_path.exists():
        return {}
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        cache: dict[str, dict[str, Any]] = {}
        for item in data.get("clips") or []:
            if "path" in item:
                cache[item["path"]] = item
        return cache
    except Exception:
        return {}


def inspect_directory(
    target_dir: Path,
    root: Path,
    frames_root: Path,
    transcripts_root: Path,
    transcriber: WhisperTranscriber,
    requested_keyframes: int,
    no_transcribe: bool,
    cached_by_path: dict[str, dict[str, Any]],
    force: bool,
    id_prefix: str = "",
) -> list[dict[str, Any]]:
    files = scan_video_files(target_dir)
    results: list[dict[str, Any]] = []

    if not files:
        print(f"[inspect] No video files found in {rel_posix(target_dir, root)}/", flush=True)
        return results

    print(f"[inspect] Found {len(files)} video clip(s) in {rel_posix(target_dir, root)}/", flush=True)
    transcripts_root.mkdir(parents=True, exist_ok=True)

    for idx, file_path in enumerate(files, start=1):
        rpath = rel_posix(file_path, root)
        stat = file_path.stat()
        size_bytes = stat.st_size
        mtime_ns = stat.st_mtime_ns
        base_id = slugify_clip_id(idx, rpath)
        clip_id = f"{id_prefix}{base_id}" if id_prefix else base_id

        cached = cached_by_path.get(rpath)
        if (
            not force
            and cached
            and cached.get("size_bytes") == size_bytes
            and cached.get("mtime_ns") == mtime_ns
            and cached.get("keyframes")
            and all((root / kf["path"]).exists() for kf in cached["keyframes"])
            and (no_transcribe or cached.get("transcript", {}).get("status") not in (None, "skipped"))
        ):
            print(f"  [{idx}/{len(files)}] Cached: {rpath} ({cached.get('duration_sec', 0):.1f}s)", flush=True)
            results.append(cached)
            continue

        print(f"  [{idx}/{len(files)}] Inspecting: {rpath} ...", flush=True)
        try:
            meta = probe_video(file_path)
        except Exception as exc:
            print(f"    [WARN] Skipping unreadable file {rpath}: {exc}", file=sys.stderr, flush=True)
            results.append(
                {
                    "clip_id": clip_id,
                    "path": rpath,
                    "filename": file_path.name,
                    "status": "corrupt_or_unreadable",
                    "error": str(exc),
                }
            )
            continue

        n_kf = choose_keyframe_count(meta["duration_sec"], requested_keyframes)
        clip_frames_dir = frames_root / clip_id
        keyframes = extract_keyframes(file_path, meta["duration_sec"], clip_frames_dir, n_kf, root)

        if no_transcribe:
            transcript = {
                "status": "skipped",
                "language": None,
                "audio_rms_db": None,
                "has_meaningful_dialogue": False,
                "full_text": "",
                "segments": [],
            }
        else:
            transcript = transcriber.transcribe_clip(file_path, meta["has_audio"], meta["duration_sec"])

        transcript_file = transcripts_root / f"{clip_id}.json"
        transcript_file.write_text(
            json.dumps(
                {
                    "clip_id": clip_id,
                    "path": rpath,
                    **transcript,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        entry = {
            "clip_id": clip_id,
            "path": rpath,
            "filename": file_path.name,
            "status": "ok",
            "size_bytes": size_bytes,
            "size_mb": round(size_bytes / (1024 * 1024), 2),
            "mtime_ns": mtime_ns,
            **meta,
            "keyframes": keyframes,
            "transcript_file": rel_posix(transcript_file, root),
            "transcript": transcript,
        }
        results.append(entry)

    return results


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="inspect_footage.py",
        description=(
            "Scan raw documentary clips, extract 3–5 visual keyframes (640px wide) per clip, "
            "transcribe dialogue via faster-whisper, and write work/footage_manifest.json."
        ),
    )
    parser.add_argument(
        "target",
        nargs="?",
        default="raw_clips",
        help="Target folder to inspect (default: ./raw_clips)",
    )
    parser.add_argument(
        "--include-reference",
        action="store_true",
        help="Also inspect ./reference if it contains reference videos and embed under 'reference_clips'.",
    )
    parser.add_argument(
        "--download-reference",
        action="append",
        default=[],
        metavar="URL",
        help="Download a YouTube/reference video into ./reference at <=720p MP4 via yt-dlp (repeatable).",
    )
    parser.add_argument(
        "--download-only",
        action="store_true",
        help="Exit immediately after finishing --download-reference downloads.",
    )
    parser.add_argument(
        "--reference-dir",
        default="reference",
        help="Directory for downloaded reference videos (default: ./reference).",
    )
    parser.add_argument(
        "--manifest",
        default=None,
        help="Output manifest JSON path (default: work/footage_manifest.json, or work/reference_manifest.json if target is reference).",
    )
    parser.add_argument(
        "--keyframes",
        type=int,
        default=0,
        help="Number of evenly spaced keyframes per clip (3–5; default: auto 3–5 by clip duration).",
    )
    parser.add_argument(
        "--whisper-model",
        default="small",
        help="faster-whisper model size (default: small; options: tiny, base, small, medium, large-v3-turbo).",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Optional ISO language code hint for Whisper (default: auto-detect multilingual).",
    )
    parser.add_argument(
        "--device",
        choices=["auto", "cpu", "cuda"],
        default="auto",
        help="Inference device for faster-whisper (default: auto).",
    )
    parser.add_argument(
        "--no-transcribe",
        action="store_true",
        help="Skip faster-whisper dialogue transcription (metadata + keyframes only).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force full re-extraction and re-transcription, ignoring cached manifest entries.",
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

    reference_dir = (root / args.reference_dir).resolve()
    if args.download_inspo:
        download_reference_videos(args.download_inspo, reference_dir)
        if args.download_only:
            print("[reference] Downloads complete.", flush=True)
            return 0

    target_dir = (root / args.target).resolve() if not Path(args.target).is_absolute() else Path(args.target).resolve()
    work_dir = root / "work"
    frames_root = work_dir / "frames"
    transcripts_root = work_dir / "transcripts"
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.manifest:
        manifest_path = (root / args.manifest).resolve() if not Path(args.manifest).is_absolute() else Path(args.manifest).resolve()
    elif target_dir.name.lower() == "reference":
        manifest_path = work_dir / "reference_manifest.json"
    else:
        manifest_path = work_dir / "footage_manifest.json"

    cached = load_cached_clips(manifest_path)
    transcriber = WhisperTranscriber(
        model_size=args.whisper_model,
        device=args.device,
        language=args.language,
    )

    clips = inspect_directory(
        target_dir=target_dir,
        root=root,
        frames_root=frames_root,
        transcripts_root=transcripts_root,
        transcriber=transcriber,
        requested_keyframes=args.keyframes,
        no_transcribe=args.no_transcribe,
        cached_by_path=cached,
        force=args.force,
    )

    reference_clips: list[dict[str, Any]] = []
    if args.include_inspo and target_dir != reference_dir and reference_dir.exists():
        reference_files = scan_video_files(reference_dir)
        if reference_files:
            reference_clips = inspect_directory(
                target_dir=reference_dir,
                root=root,
                frames_root=frames_root,
                transcripts_root=transcripts_root,
                transcriber=transcriber,
                requested_keyframes=args.keyframes,
                no_transcribe=args.no_transcribe,
                cached_by_path={},
                force=args.force,
                id_prefix="reference_",
            )

    ok_clips = [c for c in clips if c.get("status") == "ok"]
    total_duration = round(sum(float(c.get("duration_sec", 0.0)) for c in ok_clips), 2)
    dialogue_clips = sum(1 for c in ok_clips if (c.get("transcript") or {}).get("has_meaningful_dialogue"))

    manifest = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "target_directory": rel_posix(target_dir, root),
        "summary": {
            "total_clips": len(clips),
            "usable_clips": len(ok_clips),
            "corrupt_clips": len(clips) - len(ok_clips),
            "total_raw_duration_sec": total_duration,
            "total_raw_duration_min": round(total_duration / 60.0, 2),
            "clips_with_dialogue": dialogue_clips,
            "reference_clips_count": len(reference_clips),
        },
        "clips": clips,
    }
    if reference_clips:
        manifest["reference_clips"] = reference_clips

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"\n[done] Wrote manifest -> {rel_posix(manifest_path, root)} "
        f"({len(ok_clips)} usable clip(s), {total_duration:.1f}s total, {dialogue_clips} with dialogue).",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
