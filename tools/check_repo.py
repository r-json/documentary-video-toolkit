#!/usr/bin/env python3
"""Fast repository check: links resolve, named files exist, skill names match their folders, Python parses."""
import ast, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", ".venv", "work", "reference_videos"}
bad = []
files = [p for p in ROOT.rglob("*") if p.is_file() and not SKIP & set(p.relative_to(ROOT).parts) and ".claude" not in p.relative_to(ROOT).parts]
for f in files:
    rel = f.relative_to(ROOT)
    if rel.parts[0].startswith("film_"):
        continue
    if f.suffix == ".py":
        try: ast.parse(f.read_text(encoding="utf-8"))
        except SyntaxError as e: bad.append(f"{rel}: {e}")
    if f.suffix != ".md":
        continue
    text = f.read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
        if not re.match(r"https?:|mailto:", link) and "film_XX" not in link and not (f.parent / link).exists():
            bad.append(f"{rel}: broken link {link}")
    for path in set(re.findall(r"(?<![\w/])((?:\.agents/skills|assets|tools|docs)/[\w./-]+\.(?:py|md|js|cube|ttf|geojson|topojson))", text)):
        if not (ROOT / path).exists() and path != "assets/color/gold_200.cube":   # downloaded by the user
            bad.append(f"{rel}: names a missing file {path}")
for skill in sorted((ROOT / ".agents/skills").iterdir()):
    m = re.search(r"(?m)^name: (.+)$", (skill / "SKILL.md").read_text(encoding="utf-8"))
    if not m or m.group(1).strip() != skill.name:
        bad.append(f"{skill.name}: SKILL.md name does not match its folder")
print("\n".join(bad) or "repository check passed")
sys.exit(bool(bad))
