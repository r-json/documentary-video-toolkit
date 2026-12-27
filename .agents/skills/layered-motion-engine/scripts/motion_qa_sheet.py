#!/usr/bin/env python3
"""
Motion QA Contact Sheet & 10fps Motion Strip Generator
Combines a fast preview sheet, motion strips and a middle-frame check into a single zero-bloat CLI.

Usage:
  python3 .agents/skills/layered-motion-engine/scripts/motion_qa_sheet.py \
    --in work/v3_editorial/email_preview_v3.mp4 \
    --out film_01/project/qc/qa_editorial_email_sheet.jpg --cols 4 --rows 3

  python3 .agents/skills/layered-motion-engine/scripts/motion_qa_sheet.py \
    --in work/v3_editorial/email_preview_v3.mp4 \
    --out film_01/project/qc/qa_editorial_email_strip.jpg \
    --mode strip --start 1.5 --end 3.5 --fps 6
"""
from __future__ import annotations

import argparse
import io
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(path),
        ],
        text=True,
    )
    return float(json.loads(out)["format"]["duration"])


def extract_frame(path: Path, t_sec: float, w: int, h: int) -> Image.Image:
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            f"{max(0.0, t_sec):.3f}",
            "-i",
            str(path),
            "-frames:v",
            "1",
            "-vf",
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,format=rgb24",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "pipe:1",
        ]
    )
    return Image.frombytes("RGB", (w, h), raw)


def main() -> None:
    p = argparse.ArgumentParser(description="Generate timestamped QA contact sheet or motion strip.")
    p.add_argument("--in", dest="inp", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--mode", choices=["sheet", "strip"], default="sheet")
    p.add_argument("--cols", type=int, default=4)
    p.add_argument("--rows", type=int, default=3)
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--end", type=float, default=None)
    p.add_argument("--fps", type=float, default=6.0)
    p.add_argument("--cell-w", type=int, default=420)
    p.add_argument("--title", type=str, default=None)
    args = p.parse_args()

    dur = probe_duration(args.inp)
    t0 = max(0.0, args.start)
    t1 = min(max(0.0, dur - 0.12), args.end if args.end is not None else max(0.0, dur - 0.12))

    if args.mode == "sheet":
        n = max(1, args.cols * args.rows)
        times = [t0 + (t1 - t0) * (i / max(1, n - 1)) for i in range(n)]
        cols = args.cols
    else:
        step = 1.0 / max(1.0, args.fps)
        times = []
        cur = t0
        while cur <= t1 + 1e-4 and len(times) < 24:
            times.append(cur)
            cur += step
        cols = min(6, max(1, len(times)))

    rows = (len(times) + cols - 1) // cols
    cw = args.cell_w
    ch = int(round(cw * 9 / 16))
    pad = 10
    hdr = 44
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * pad, hdr + rows * (ch + 24) + (rows + 1) * pad), (16, 15, 14))
    dr = ImageDraw.Draw(sheet)

    title = args.title or f"Motion QA ({args.mode.upper()}): {args.inp.name} ({dur:.2f}s) — Safe Zone & Easing Inspection"
    dr.text((pad, 14), title, fill=(243, 239, 230))

    for i, ts in enumerate(times):
        im = extract_frame(args.inp, ts, cw, ch)
        c, r = i % cols, i // cols
        x = pad + c * (cw + pad)
        y = hdr + pad + r * (ch + 24 + pad)
        sheet.paste(im, (x, y))
        # Subtle bottom-10% subtitle safe-zone dashed reference line (yellow)
        sy = y + int(round(ch * 0.90))
        dr.line([(x, sy), (x + cw, sy)], fill=(217, 164, 65), width=1)
        dr.rectangle([x, y, x + cw, y + ch], outline=(62, 58, 52), width=1)
        dr.text((x + 4, y + ch + 4), f"#{i+1:02d}  t={ts:05.2f}s", fill=(210, 204, 194))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out, quality=90)
    print(f"[MOTION QA] Wrote {args.out} ({len(times)} frames, {sheet.size[0]}x{sheet.size[1]})")


if __name__ == "__main__":
    main()
