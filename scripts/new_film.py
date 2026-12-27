#!/usr/bin/env python3
"""Auto-detect the highest existing film_XX folder and scaffold the next one."""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED_FONTS_DIR = ROOT / "assets" / "fonts"


def next_film_number() -> int:
    highest = 0
    for p in ROOT.iterdir():
        if p.is_dir():
            m = re.match(r"^film_(\d+)(?:_|$)", p.name)
            if m:
                highest = max(highest, int(m.group(1)))
    return highest + 1


def main():
    num = next_film_number()
    slug = ""
    if len(sys.argv) > 1:
        raw = re.sub(r"[^a-zA-Z0-9]+", "_", sys.argv[1].strip().lower()).strip("_")
        if raw:
            slug = f"_{raw}"
    folder_name = f"film_{num:02d}{slug}"
    base = ROOT / folder_name
    if base.exists():
        print(f"ERROR: {base} already exists!", file=sys.stderr)
        sys.exit(1)

    dirs = [
        "raw_clips",
        "audio/voiceover",
        "audio/music",
        "audio/sfx",
        "audio/stems",
        "scripts",
        "subtitles",
        "project/scripts",
        "project/timelines",
        "project/motion",
        "project/fonts",
        "project/qc",
        "exports",
        "launch_kit/thumbnail",
        "launch_kit/teasers",
    ]
    for d in dirs:
        target = base / d
        target.mkdir(parents=True, exist_ok=True)
        (target / ".gitkeep").touch()

    # Copy verified cinema serif fonts from shared assets/fonts/ into project/fonts/
    copied_fonts = []
    if SHARED_FONTS_DIR.exists():
        for font_file in sorted(SHARED_FONTS_DIR.glob("*.ttf")) + sorted(SHARED_FONTS_DIR.glob("*.otf")):
            dest = base / "project" / "fonts" / font_file.name
            shutil.copy2(font_file, dest)
            copied_fonts.append(font_file.name)

    print(f"Created new film project: {folder_name}/")
    for d in dirs:
        print(f"  - {folder_name}/{d}/")
    if copied_fonts:
        print(f"  - Copied {len(copied_fonts)} verified cinema serif font(s) -> {folder_name}/project/fonts/")
    else:
        print(
            "  [WARN] No fonts found in assets/fonts/. Run `python3 tools/ensure_cinema_fonts.py` before rendering.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
