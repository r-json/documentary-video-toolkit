#!/usr/bin/env python3
"""
fetch_public_domain_music.py — Collect tracks labelled Public Domain / CC0 for a
Documentary Music & SFX Library in ./music/ from Internet Archive.

Buckets (target: 3-4 verified tracks each):
  01_cold_open_tension  (90-480s) -> suggested_act: "cold_open"
  02_moody_ambient      (90-480s) -> suggested_act: "intro"
  03_cinematic_buildup  (90-480s) -> suggested_act: "build_up / climax"
  04_warm_outro         (90-480s) -> suggested_act: "outro"
  05_sfx_textures       (3-60s)   -> suggested_act: "transition / sfx"

WARNING: Internet Archive licence labels are typed in by uploaders and are often wrong. Commercial songs and
film scores do turn up marked CC0. Check who really owns every track before you publish with it.

Outputs:
  ./music/music_catalog.json
  ./music/credits_and_licenses.md
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import internetarchive as ia

AUDIO_EXTENSIONS = {".mp3", ".wav", ".flac", ".ogg"}
PREFERRED_EXT_ORDER = {".mp3": 0, ".ogg": 1, ".flac": 2, ".wav": 3}

EXCLUDED_KEYWORDS = {
    "podcast",
    "audiobook",
    "speech",
    "spoken",
    "interview",
    "vocals",
    "vocal",
    "lyrics",
    "lyric",
    "rap",
    "hip-hop",
    "hiphop",
    "metal",
    "sermon",
    "lecture",
    "radio show",
    "newscast",
    "drama",
    "comedy",
    "singing",
    "sung",
    "choir",
    "opera",
    "karaoke",
    "librivox",
    "audio book",
    "audiobooks",
    "chapter",
    "reading",
    "novel",
    "poem",
    "poetry",
    "essay",
    "fiction",
    "narration",
    "narrated",
    "broadcast",
}

EXCLUDE_QUERY_CLAUSE = (
    "-collection:librivoxaudio -collection:audio_bookspoetry -collection:podcasts "
    "-subject:podcast -subject:audiobook -subject:speech -subject:spoken -subject:interview "
    "-subject:vocals -subject:lyrics -subject:rap -subject:metal"
)

BUCKET_CONFIGS: list[dict[str, Any]] = [
    {
        "name": "01_cold_open_tension",
        "suggested_act": "cold_open",
        "min_dur": 90.0,
        "max_dur": 480.0,
        "target_count": 4,
        "queries": [
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND ("dark ambient" OR "atmospheric drone" OR "ambient drone") AND {EXCLUDE_QUERY_CLAUSE}',
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND (suspense OR tension OR brooding) AND instrumental AND {EXCLUDE_QUERY_CLAUSE}',
        ],
    },
    {
        "name": "02_moody_ambient",
        "suggested_act": "intro",
        "min_dur": 90.0,
        "max_dur": 480.0,
        "target_count": 4,
        "queries": [
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND ("solo piano" OR "ambient piano" OR "solo cello") AND {EXCLUDE_QUERY_CLAUSE}',
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND (minimalist OR melancholic) AND ambient AND {EXCLUDE_QUERY_CLAUSE}',
        ],
    },
    {
        "name": "03_cinematic_buildup",
        "suggested_act": "build_up / climax",
        "min_dur": 90.0,
        "max_dur": 480.0,
        "target_count": 4,
        "queries": [
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND (cinematic OR "film score" OR "post-rock") AND instrumental AND {EXCLUDE_QUERY_CLAUSE}',
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND (orchestral OR strings) AND (dramatic OR emotional OR crescendo) AND {EXCLUDE_QUERY_CLAUSE}',
        ],
    },
    {
        "name": "04_warm_outro",
        "suggested_act": "outro",
        "min_dur": 90.0,
        "max_dur": 480.0,
        "target_count": 4,
        "queries": [
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND ("acoustic guitar" OR "gentle piano" OR "warm piano") AND instrumental AND {EXCLUDE_QUERY_CLAUSE}',
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND (peaceful OR calm OR soft) AND (piano OR guitar) AND {EXCLUDE_QUERY_CLAUSE}',
        ],
    },
    {
        "name": "05_sfx_textures",
        "suggested_act": "transition / sfx",
        "min_dur": 3.0,
        "max_dur": 60.0,
        "target_count": 4,
        "queries": [
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND ("sound effect" OR sfx) AND (wind OR rain OR ambience OR riser OR swell OR whoosh) AND {EXCLUDE_QUERY_CLAUSE}',
            f'mediatype:audio AND (licenseurl:*publicdomain* OR licenseurl:*zero*) AND ("field recording" OR "room tone") AND (rain OR wind OR forest OR ocean) AND {EXCLUDE_QUERY_CLAUSE}',
        ],
    },
]


@dataclass
class VerifiedTrack:
    path: str
    bucket: str
    duration_sec: float
    mean_lufs: float | None
    lra: float | None
    suggested_act: str
    title: str
    creator: str
    archive_id: str
    archive_url: str
    license_url: str
    source_filename: str


def slugify(text: str, max_len: int = 48) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()
    return (cleaned[:max_len].strip("_") or "track")


def has_excluded_text(text: str) -> bool:
    lower = text.lower()
    for kw in EXCLUDED_KEYWORDS:
        if re.search(rf"\b{re.escape(kw)}\b", lower):
            return True
    return False


def is_valid_pd_or_cc0(license_url: str) -> bool:
    if not license_url:
        return False
    lu = license_url.lower()
    return ("publicdomain" in lu) or ("/zero/" in lu) or ("cc0" in lu)


def ffprobe_audio(file_path: Path) -> tuple[bool, float, str]:
    """Verify file is playable audio via ffprobe. Returns (ok, duration_sec, codec_name)."""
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
        return False, 0.0, ""
    try:
        data = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError:
        return False, 0.0, ""

    streams = data.get("streams") or []
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if a_stream is None:
        return False, 0.0, ""

    dur = 0.0
    for cand in (a_stream.get("duration"), (data.get("format") or {}).get("duration")):
        if cand is not None:
            try:
                dur = float(cand)
                if dur > 0:
                    break
            except (TypeError, ValueError):
                pass
    return dur > 0, round(dur, 2), str(a_stream.get("codec_name") or "")


def analyze_loudness(file_path: Path) -> tuple[float | None, float | None]:
    """Compute integrated loudness (LUFS) and loudness range (LRA) via ffmpeg ebur128."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        str(file_path),
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    stderr = proc.stderr or ""
    mean_lufs: float | None = None
    lra: float | None = None

    m_i = re.findall(r"\bI:\s*(-?\d+(?:\.\d+)?)\s*LUFS", stderr)
    if m_i:
        mean_lufs = float(m_i[-1])
    m_lra = re.findall(r"\bLRA:\s*(-?\d+(?:\.\d+)?)\s*LU", stderr)
    if m_lra:
        lra = float(m_lra[-1])

    if mean_lufs is None:
        # Fallback to volumedetect mean_volume
        vd = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-i",
                str(file_path),
                "-af",
                "volumedetect",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
        )
        m_mean = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", vd.stderr or "")
        if m_mean:
            mean_lufs = float(m_mean.group(1))

    return mean_lufs, lra


def download_file(url: str, dest: Path, timeout: int = 45) -> bool:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "footage-editing-bgm-fetcher/1.0 (https://archive.org)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False
            with open(dest, "wb") as f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
        return dest.exists() and dest.stat().st_size > 1024
    except Exception:
        if dest.exists():
            try:
                dest.unlink()
            except OSError:
                pass
        return False


def pick_audio_files_from_item(item_files: list[dict[str, Any]], min_dur: float, max_dur: float) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for f in item_files:
        name = str(f.get("name") or "")
        ext = Path(name).suffix.lower()
        if ext not in AUDIO_EXTENSIONS:
            continue
        if f.get("source") not in (None, "original", "derivative"):
            continue
        # Skip huge files (> 40 MB) to keep library lean
        size_raw = f.get("size")
        try:
            size_bytes = int(size_raw) if size_raw is not None else 0
        except (TypeError, ValueError):
            size_bytes = 0
        if size_bytes > 40 * 1024 * 1024 or (size_bytes > 0 and size_bytes < 10_000):
            continue
        # Check duration hint if provided by Archive.org metadata
        length_raw = f.get("length")
        if length_raw is not None:
            try:
                dur = float(length_raw)
                if dur < min_dur or dur > max_dur:
                    continue
            except (TypeError, ValueError):
                pass
        candidates.append(f)

    # Sort preferring original mp3/ogg, smaller clean sizes
    candidates.sort(
        key=lambda f: (
            0 if f.get("source") == "original" else 1,
            PREFERRED_EXT_ORDER.get(Path(str(f.get("name") or "")).suffix.lower(), 9),
        )
    )
    return candidates


def fetch_bucket(
    bucket_cfg: dict[str, Any],
    music_root: Path,
    used_archive_ids: set[str],
    max_search_per_query: int = 40,
) -> list[VerifiedTrack]:
    name = bucket_cfg["name"]
    suggested_act = bucket_cfg["suggested_act"]
    min_dur = float(bucket_cfg["min_dur"])
    max_dur = float(bucket_cfg["max_dur"])
    target_count = int(bucket_cfg["target_count"])

    bucket_dir = music_root / name
    bucket_dir.mkdir(parents=True, exist_ok=True)

    verified: list[VerifiedTrack] = []
    print(f"\n=== BUCKET: {name} (target={target_count}, dur={min_dur:.0f}-{max_dur:.0f}s) ===", flush=True)

    for query in bucket_cfg["queries"]:
        if len(verified) >= target_count:
            break
        try:
            search = ia.search_items(
                query,
                fields=["identifier", "title", "creator", "subject", "licenseurl", "description"],
                sorts=["downloads desc"],
            )
        except Exception as exc:
            print(f"  [WARN] Search failed: {exc}", flush=True)
            continue

        checked = 0
        for result in search:
            if len(verified) >= target_count or checked >= max_search_per_query:
                break
            checked += 1

            ident = str(result.get("identifier") or "").strip()
            if not ident or ident in used_archive_ids:
                continue

            license_url = str(result.get("licenseurl") or "").strip()
            if not is_valid_pd_or_cc0(license_url):
                continue

            title_raw = result.get("title") or ident
            title = title_raw[0] if isinstance(title_raw, list) else str(title_raw)
            creator_raw = result.get("creator") or "Unknown / Public Domain"
            creator = ", ".join(creator_raw) if isinstance(creator_raw, list) else str(creator_raw)
            subject_raw = result.get("subject") or ""
            subject = " ".join(subject_raw) if isinstance(subject_raw, list) else str(subject_raw)
            desc_raw = result.get("description") or ""
            desc = " ".join(desc_raw) if isinstance(desc_raw, list) else str(desc_raw)

            if has_excluded_text(f"{title} {subject} {desc[:300]}"):
                continue

            try:
                item = ia.get_item(ident)
                meta = item.metadata or {}
                meta_license = str(meta.get("licenseurl") or license_url).strip()
                if not is_valid_pd_or_cc0(meta_license):
                    continue
                files = item.files or []
            except Exception:
                continue

            audio_candidates = pick_audio_files_from_item(files, min_dur, max_dur)
            if not audio_candidates:
                continue

            # Try up to 2 audio files from this item
            for af in audio_candidates[:2]:
                if len(verified) >= target_count:
                    break
                fname = str(af.get("name") or "")
                ext = Path(fname).suffix.lower()
                if has_excluded_text(fname):
                    continue

                url = f"https://archive.org/download/{ident}/{urllib.request.quote(fname)}"
                idx_num = len(verified) + 1
                local_name = f"{idx_num:02d}_{slugify(Path(fname).stem, 40)}{ext}"
                local_path = bucket_dir / local_name

                print(f"  [try] {ident} -> {fname}", flush=True)
                ok_dl = download_file(url, local_path)
                if not ok_dl:
                    continue

                ok_probe, dur_sec, codec = ffprobe_audio(local_path)
                if not ok_probe or dur_sec < min_dur or dur_sec > max_dur:
                    print(f"    [drop] invalid/duration={dur_sec:.1f}s (want {min_dur:.0f}-{max_dur:.0f}s)", flush=True)
                    local_path.unlink(missing_ok=True)
                    continue

                mean_lufs, lra = analyze_loudness(local_path)
                rel_path = f"music/{name}/{local_name}"
                track = VerifiedTrack(
                    path=rel_path,
                    bucket=name,
                    duration_sec=dur_sec,
                    mean_lufs=mean_lufs,
                    lra=lra,
                    suggested_act=suggested_act,
                    title=title.strip()[:120],
                    creator=creator.strip()[:100],
                    archive_id=ident,
                    archive_url=f"https://archive.org/details/{ident}",
                    license_url=meta_license,
                    source_filename=fname,
                )
                verified.append(track)
                used_archive_ids.add(ident)
                lufs_str = f"{mean_lufs:.1f} LUFS" if mean_lufs is not None else "n/a"
                lra_str = f"{lra:.1f} LU" if lra is not None else "n/a"
                print(f"    [OK] {local_name} | {dur_sec:.1f}s | {codec} | {lufs_str} | LRA {lra_str}", flush=True)
                break  # 1 track per Archive item for variety

    return verified


def write_outputs(all_tracks: list[VerifiedTrack], music_root: Path) -> None:
    catalog_path = music_root / "music_catalog.json"
    credits_path = music_root / "credits_and_licenses.md"

    counts: dict[str, int] = {}
    for t in all_tracks:
        counts[t.bucket] = counts.get(t.bucket, 0) + 1

    catalog_data = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_tracks": len(all_tracks),
        "bucket_counts": counts,
        "tracks": [asdict(t) for t in all_tracks],
    }
    catalog_path.write_text(json.dumps(catalog_data, indent=2, ensure_ascii=False), encoding="utf-8")

    md_lines = [
        "# Documentary Music & SFX Library — Credits & Licenses",
        "",
        f"Generated: `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}`",
        "",
        "All audio files listed below were sourced from **Internet Archive** under **Public Domain / CC0** licenses",
        "(`licenseurl:*publicdomain*` or `licenseurl:*zero*`). **These labels come from uploaders and can be wrong: check the real owner of every track before publishing.**",
        "",
        f"- **Total Tracks (licence label found, ownership not checked):** `{len(all_tracks)}`",
        "",
        "| Filename | Bucket | Duration | Mean LUFS | Title | Creator | License | Archive.org URL |",
        "| --- | --- | ---: | ---: | --- | --- | --- | --- |",
    ]
    for t in all_tracks:
        fname = Path(t.path).name
        lufs_s = f"{t.mean_lufs:.1f}" if t.mean_lufs is not None else "n/a"
        title_s = t.title.replace("|", "/")
        creator_s = t.creator.replace("|", "/")
        lic_label = "CC0 / Zero" if "zero" in t.license_url.lower() else "Public Domain"
        md_lines.append(
            f"| `{fname}` | `{t.bucket}` | `{t.duration_sec:.1f}s` | `{lufs_s}` | {title_s} | {creator_s} | [{lic_label}]({t.license_url}) | [archive.org]({t.archive_url}) |"
        )
    md_lines.append("")
    credits_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"\n[written] {catalog_path}", flush=True)
    print(f"[written] {credits_path}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch BGM & SFX labelled Public Domain / CC0 from Internet Archive.")
    parser.add_argument("--music-dir", default="music", help="Output music library directory (default: music)")
    parser.add_argument("--target-per-bucket", type=int, default=4, help="Target verified tracks per bucket (default: 4)")
    args = parser.parse_args()

    music_root = Path(args.music_dir).resolve()
    music_root.mkdir(parents=True, exist_ok=True)

    used_archive_ids: set[str] = set()
    all_tracks: list[VerifiedTrack] = []

    for cfg in BUCKET_CONFIGS:
        cfg_copy = dict(cfg)
        cfg_copy["target_count"] = args.target_per_bucket
        tracks = fetch_bucket(cfg_copy, music_root, used_archive_ids)
        all_tracks.extend(tracks)

    write_outputs(all_tracks, music_root)

    print("\n=== SUMMARY: TRACKS PER BUCKET ===", flush=True)
    for cfg in BUCKET_CONFIGS:
        b = cfg["name"]
        c = sum(1 for t in all_tracks if t.bucket == b)
        print(f"  - {b}: {c} track(s)", flush=True)
    print(f"  TOTAL: {len(all_tracks)} track(s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
