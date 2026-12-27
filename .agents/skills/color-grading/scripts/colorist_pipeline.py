#!/usr/bin/env python3
"""
colorist_pipeline.py — Canonical Color Pipeline Wrapper & 6-Scene Proof Generator
for the color-grading sub-skill.

Directly executes the canonical color grading pipeline stored in assets/color/:
  - assets/color/film_print_grade.py (build_film_print_grade)
  - assets/color/warm_negative_film.cube (primary 3D LUT)
  - assets/color/print_film_emulation.cube (companion film-print LUT)
  - assets/color/warm_film_node_tree.md (DaVinci reference)

NO custom LUT generation, NO inspiration-video color comparison, and NO competing
creative FFmpeg color filters stacked on top of build_film_print_grade.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[4]
COLOR_DIR = REPO_ROOT / "assets" / "color"
DEFAULT_LUT = COLOR_DIR / "warm_negative_film.cube"

if str(COLOR_DIR) not in sys.path:
    sys.path.insert(0, str(COLOR_DIR))

from film_print_grade import build_film_print_grade  # noqa: E402

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".m4v", ".avi", ".webm"}


def is_hdr_clip(video_path: Path) -> bool:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=color_transfer",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    tr = proc.stdout.strip().lower()
    return tr in ("arib-std-b67", "smpte2084")


def build_technical_preprep(input_label: str, output_label: str, hdr: bool, pre_exposure_ev: float = 0.0) -> str:
    """Minimal technical pre-prep ONLY: HDR->Rec.709 tone-mapping + optional severe exposure rescue."""
    steps: list[str] = []
    if hdr:
        steps.append(
            "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
            "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
        )
    if abs(pre_exposure_ev) >= 0.05:
        gamma = round(2.0 ** (pre_exposure_ev * 0.45), 3)
        steps.append(f"eq=gamma={gamma}")
    if not steps:
        steps.append("format=yuv420p")
    return f"[{input_label}]{','.join(steps)}[{output_label}]"


def apply_canonical_grade(
    input_video: Path,
    output_video: Path,
    lut_path: Path = DEFAULT_LUT,
    pre_exposure_ev: float = 0.0,
) -> Path:
    """Apply minimal technical pre-prep + canonical assets/color/film_print_grade.py (build_film_print_grade)."""
    if not lut_path.is_file():
        raise FileNotFoundError(f"Canonical LUT not found: {lut_path}")

    hdr = is_hdr_clip(input_video)
    preprep = build_technical_preprep("0:v", "v_prepped", hdr=hdr, pre_exposure_ev=pre_exposure_ev)
    grade_chain = build_film_print_grade("v_prepped", "v_graded", lut_path)
    fc = f"{preprep};{grade_chain}"

    output_video.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(input_video),
        "-filter_complex",
        fc,
        "-map",
        "[v_graded]",
        "-map",
        "0:a?",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "copy",
        str(output_video),
    ]
    subprocess.run(cmd, check=True)
    return output_video


def _extract_pair(clip: Path, lut_path: Path, tmp_dir: Path, idx: int) -> tuple[Image.Image, Image.Image]:
    hdr = is_hdr_clip(clip)
    raw_png = tmp_dir / f"raw_{idx}.png"
    grd_png = tmp_dir / f"grd_{idx}.png"

    # Probe duration to pick a clean mid-clip timestamp
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(clip),
        ],
        capture_output=True,
        text=True,
    )
    try:
        dur = float(probe.stdout.strip())
    except ValueError:
        dur = 2.0
    seek = max(0.0, min(dur * 0.4, max(0.0, dur - 0.2)))

    scale = "scale=960:540:force_original_aspect_ratio=increase,crop=960:540"
    preprep_raw = build_technical_preprep("0:v", "v_prepped", hdr=hdr)
    fc_raw = f"{preprep_raw};[v_prepped]{scale}[v_out]"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{seek:.2f}", "-i", str(clip),
            "-filter_complex", fc_raw, "-map", "[v_out]",
            "-frames:v", "1", str(raw_png),
        ],
        check=True,
    )

    grade_chain = build_film_print_grade("v_prepped", "v_graded", lut_path)
    fc_grd = f"{preprep_raw};{grade_chain};[v_graded]{scale}[v_out]"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{seek:.2f}", "-i", str(clip),
            "-filter_complex", fc_grd, "-map", "[v_out]",
            "-frames:v", "1", str(grd_png),
        ],
        check=True,
    )
    return Image.open(raw_png).convert("RGB"), Image.open(grd_png).convert("RGB")


def generate_color_proof_sheet(
    clips: list[Path],
    out_jpg: Path,
    lut_path: Path = DEFAULT_LUT,
) -> Path:
    """Build 6-scene side-by-side qc_color_proof.jpg (Raw Rec.709 vs Final build_film_print_grade)."""
    selected = clips[:6]
    if not selected:
        raise ValueError("No video clips provided for color proof sheet.")

    tile_w, tile_h = 960, 540
    header_h = 44
    row_h = tile_h + 28
    canvas = Image.new("RGB", (tile_w * 2 + 24, header_h + len(selected) * row_h + 12), (20, 18, 16))
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (16, 14),
        f"CANONICAL COLOR PROOF — LEFT: Raw Rec.709  |  RIGHT: assets/color/film_print_grade.py + {lut_path.name}",
        fill=(243, 239, 230),
    )

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for idx, clip in enumerate(selected):
            raw_im, grd_im = _extract_pair(clip, lut_path, tmp, idx)
            y = header_h + idx * row_h
            canvas.paste(raw_im, (8, y))
            canvas.paste(grd_im, (tile_w + 16, y))
            draw.text((14, y + tile_h + 6), f"Scene {idx + 1}: {clip.name} (Raw Rec.709)", fill=(210, 204, 194))
            draw.text((tile_w + 22, y + tile_h + 6), f"Scene {idx + 1}: build_film_print_grade + {lut_path.name}", fill=(226, 180, 90))

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=92)
    return out_jpg


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Apply canonical assets/color/film_print_grade.py + warm_negative_film.cube or export 6-scene qc_color_proof.jpg."
    )
    parser.add_argument("--apply", type=Path, default=None, help="Input video to grade via build_film_print_grade.")
    parser.add_argument("--proof", type=Path, default=None, help="Directory of raw_clips/ or single video to build 6-scene proof sheet.")
    parser.add_argument("--clips", type=Path, nargs="*", default=None, help="Explicit list of up to 6 clip paths for --proof.")
    parser.add_argument("--output", type=Path, required=True, help="Output video path (--apply) or JPG path (--proof).")
    parser.add_argument("--lut", type=Path, default=DEFAULT_LUT, help="Canonical .cube LUT path (default: assets/color/warm_negative_film.cube).")
    parser.add_argument("--pre-ev", type=float, default=0.0, help="Optional technical pre-exposure rescue (EV) for severely blown/dark clips only.")
    args = parser.parse_args()

    if args.apply:
        out = apply_canonical_grade(args.apply, args.output, lut_path=args.lut, pre_exposure_ev=args.pre_ev)
        print(json.dumps({"status": "ok", "mode": "apply", "output": str(out), "lut": str(args.lut)}))
        return 0

    if args.proof or args.clips:
        clip_list: list[Path] = []
        if args.clips:
            clip_list = [c for c in args.clips if c.is_file()]
        elif args.proof and args.proof.is_dir():
            all_vids = sorted(p for p in args.proof.rglob("*") if p.is_file() and p.suffix.lower() in VIDEO_EXTS)
            if len(all_vids) <= 6:
                clip_list = all_vids
            else:
                step = len(all_vids) / 6.0
                clip_list = [all_vids[int(i * step)] for i in range(6)]
        elif args.proof and args.proof.is_file():
            clip_list = [args.proof]
        out = generate_color_proof_sheet(clip_list, args.output, lut_path=args.lut)
        print(json.dumps({"status": "ok", "mode": "proof", "scenes": len(clip_list), "output": str(out)}))
        return 0

    parser.error("Specify either --apply <video> or --proof <raw_clips_dir> / --clips <c1 ... c6>.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
