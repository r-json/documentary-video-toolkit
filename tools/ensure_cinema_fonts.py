#!/usr/bin/env python3
"""
Verify and (if missing) download verified cinema serif fonts into assets/fonts/.
Ensures builds never silently fall back to Arial, DejaVu Sans, Roboto, or other sans-serif fonts.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED_FONTS_DIR = ROOT / "assets" / "fonts"

APPROVED_FAMILIES = (
    "Cormorant Garamond",
    "EB Garamond",
    "Libre Baskerville",
)

# Direct static TTF sources via Google Fonts CSS API
FONT_SPECS = [
    {
        "filename": "CormorantGaramond-Medium.ttf",
        "family": "Cormorant Garamond",
        "css_url": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500",
    },
    {
        "filename": "CormorantGaramond-SemiBold.ttf",
        "family": "Cormorant Garamond",
        "css_url": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600",
    },
    {
        "filename": "EBGaramond-Medium.ttf",
        "family": "EB Garamond",
        "css_url": "https://fonts.googleapis.com/css2?family=EB+Garamond:wght@500",
    },
    {
        "filename": "LibreBaskerville-Regular.ttf",
        "family": "Libre Baskerville",
        "css_url": "https://fonts.googleapis.com/css2?family=Libre+Baskerville:wght@400",
    },
]


def is_valid_font_binary(path: Path) -> bool:
    if not path.exists() or not path.is_file() or path.stat().st_size < 10_000:
        return False
    header = path.read_bytes()[:4]
    # TrueType (\x00\x01\x00\x00 or 'true') or OpenType ('OTTO')
    return header in (b"\x00\x01\x00\x00", b"OTTO", b"true")


def query_font_family(path: Path) -> str:
    if not shutil.which("fc-query"):
        return ""
    proc = subprocess.run(
        ["fc-query", "--format=%{family}", str(path)],
        capture_output=True,
        text=True,
    )
    return proc.stdout.strip() if proc.returncode == 0 else ""


def download_from_google_fonts(css_url: str, dest: Path) -> None:
    req = urllib.request.Request(css_url, headers={"User-Agent": "curl/8.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        css = resp.read().decode("utf-8")
    m = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+\.ttf)\)", css)
    if not m:
        raise RuntimeError(f"Could not find static TTF URL in CSS from {css_url}")
    ttf_url = m.group(1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(ttf_url, timeout=30) as resp:
        dest.write_bytes(resp.read())


def main() -> int:
    parser = argparse.ArgumentParser(description="Ensure verified cinema serif fonts exist in assets/fonts/.")
    parser.add_argument("--verify", action="store_true", help="Verify only (do not download).")
    parser.add_argument("--copy-to", type=Path, default=None, help="Copy verified fonts into a film_XX/project/fonts dir.")
    args = parser.parse_args()

    SHARED_FONTS_DIR.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []

    for spec in FONT_SPECS:
        dest = SHARED_FONTS_DIR / spec["filename"]
        if not is_valid_font_binary(dest):
            if args.verify:
                failures.append(f"Missing or corrupt font: {dest}")
                continue
            print(f"[DOWNLOAD] Fetching {spec['filename']} ({spec['family']})...")
            try:
                download_from_google_fonts(spec["css_url"], dest)
            except Exception as exc:
                failures.append(f"Failed downloading {spec['filename']}: {exc}")
                continue

        if not is_valid_font_binary(dest):
            failures.append(f"Invalid TTF/OTF binary after check: {dest}")
            continue

        fam = query_font_family(dest)
        if fam and spec["family"].lower() not in fam.lower():
            failures.append(f"Font family mismatch for {dest.name}: expected '{spec['family']}', got '{fam}'")
            continue

        print(f"[OK] {dest.relative_to(ROOT)} ({dest.stat().st_size // 1024} KB) -> {fam or spec['family']}")

    if args.copy_to is not None:
        args.copy_to.mkdir(parents=True, exist_ok=True)
        for spec in FONT_SPECS:
            src = SHARED_FONTS_DIR / spec["filename"]
            if src.exists():
                shutil.copy2(src, args.copy_to / src.name)
        print(f"[COPY] Synced verified cinema serif fonts -> {args.copy_to}")

    if failures:
        for err in failures:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
