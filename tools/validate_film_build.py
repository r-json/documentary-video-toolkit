#!/usr/bin/env python3
"""
tools/validate_film_build.py — Mandatory Pre-Render & Master Validation Gate

Programmatically enforces all 10 Non-Negotiable Cinematic Editorial Documentary
Rules (AGENTS.md) and BLOCKS final rendering (non-zero exit code) on any violation:

  1. Sequential isolated project scaffolding (film_XX/) + mandatory Step 1
     auto-script deliverables (scripts/narration_script.md AND
     scripts/production_blueprint.md) + optional Phase 0 cinema_grammar_blueprint.md.
  2. Zero clip recycling (duplicate_count == 0, max 1 explicitly tagged CALLBACK
     between Cold Open and Outro) + Ruthless Curation (best shots only, ZERO
     utilization quota trap) + clip_usage_audit.json generation.
  3. All-Out Editorial Motion-Graphics Density & Anti-AI-Slop / Conflict Filter:
     requires real compositor-rendered motion assets woven across the film (rejects
     bare 0-2 token graphic timelines), blocks location_stamp / callout_text /
     chapter_card / slow_push_in / TikTok slop / crude FFmpeg zoompan, and blocks
     global raw-audio muting.
  4. Dynamic ASL Pacing Contrast: verifies both kinetic cuts (<= 2.4s) and earned
     holds (>= 4.2s) with real duration variance (blocks monotonous flat pacing).
  5. Canonical Color Pipeline: verifies assets/color/film_print_grade.py
     (build_film_print_grade), assets/color/warm_negative_film.cube, and
     assets/color/warm_film_node_tree.md exist and are invoked by
     the render script; blocks retired reference_matched.cube / custom LUT generation.
  6. Verified static cinema serif font (Cormorant Garamond / EB Garamond /
     Libre Baskerville) explicitly loaded via fontsdir= with ZERO sans-serif
     fallbacks + strict cinema subtitle styling validation.
  7. Strict caption lock: 100% word-for-word diff between subtitles (.ass/.srt)
     and locked scripts/narration_script.md (exact proper-noun capitalization).
  8. 3-Mode Documentary Breathing Ratio (Mode A Verite / Mode B Musical / Mode C VO).
  9. Rule 10 Strict Location & Visual Context Alignment (100% dual-verified match).
 10. Post-assembly VO re-transcription check on vo_master.wav verifying
     repeated_sentence_count == 0, false_start_count == 0, duplicate_4gram_count == 0
     + project/qc/vo_cleanup_audit.md.
 11. Broadcast audio loudness master check (-14.0 LUFS +/- 1.0, <= -1.0 dBTP)
     + automated Audio Seam / Discontinuity Check across cut boundaries.
 13. Layered motion craft: each graphic's .motion.json (measured by the engine) shows
     real depth, 12 fps stepping (15 in a 30 fps film), no blur on graphics, a camera
     that never stops, staggered entrances and no zoompan in any project script.
 14. Dynamic music variety: cue sheet with moods and written bridges, plus the music
     stem itself measured for distinct movements, level contour and drops to silence.
     One flat loop fails.
 15. Tactile micro-SFX: an audible effect within one frame of every graphic movement.
     Checks 13-15 block new films and can be relaxed for one run with `--craft legacy`.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SHARED_FONTS_DIR = ROOT / "assets" / "fonts"

MEDIA_VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".m4v", ".webm", ".mts", ".m2ts"}
MEDIA_PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff"}
ALL_RAW_MEDIA_EXTS = MEDIA_VIDEO_EXTS | MEDIA_PHOTO_EXTS

APPROVED_SERIF_FAMILIES = (
    "Cormorant Garamond",
    "EB Garamond",
    "Libre Baskerville",
)

BANNED_FALLBACK_FONTS = (
    "arial",
    "dejavu sans",
    "roboto",
    "helvetica",
    "liberation sans",
    "noto sans",
    "open sans",
    "inter",
    "montserrat",
    "impact",
    "comic sans",
    "sans-serif",
)

BANNED_AI_SLOP_FIELDS = (
    "location_stamp",
    "callout_text",
    "chapter_card",
)

# Synthetic non-raw clip identifiers ignored during raw clip accounting
SYNTHETIC_CLIP_PATTERNS = (
    "__black__",
    "__title__",
    "__editorial__",
    "__map__",
    "__document__",
    "__editorial__",
    "__motion__",
    "color=c=black",
)

EDITORIAL_MOTION_TYPES = {
    "editorial_motion",
    "editorial_canvas",
    "map_canvas",
    "motion_graphic",
    "document_highlight",
    "archival_document_reveal",
    "photo_board",
    "cutout_parallax",
    "cutout_text_behind",
    "cutout_historical_staging",
    "timeline_graphic",
    "historical_timeline",
    "historical_map_evolution",
    "split_comparison",
    "past_vs_present_split",
    "data_diagram",
    "urban_system_explainer",
    "chapter_opener",
    "bespoke_chapter_opener",
    "match_cut_bridge",
}

HISTORY_EXPLAINER_ARCHETYPES = {
    "historical_timeline",
    "historicaltimeline",
    "timeline_graphic",
    "timelinegraphic",
    "historical_map_evolution",
    "historicalmapevolution",
    "archival_document_reveal",
    "archivaldocumentreveal",
    "past_vs_present_split",
    "pastvspresentsplit",
    "urban_system_explainer",
    "urbansystemexplainer",
    "cutout_historical_staging",
    "cutouthistoricalstaging",
    "data_diagram",
    "datadiagram",
    "split_comparison",
    "splitcomparison",
}

EDITORIAL_MOTION_PATH_HINTS = (
    "/motion/",
    "v3_editorial",
    "editorial_",
    "editorial_",
    "flight_map",
    "map_",
    "photo_board",
    "cutout_",
    "timeline_",
    "split_",
    "diagram_",
    "chapter_opener",
    "history_",
    "historical_",
    "archival_",
    "era_",
    "evolution_",
)

# Short all-caps acronyms allowed inside sentence-case subtitles
ALLOWED_ALLCAPS_WORDS = {
    "I", "A", "AI", "API", "UI", "UX", "VO", "SFX", "BGM", "QC", "LUT", "HDR",
    "NAIA", "MRT", "LRT", "EDSA", "SG", "PH", "US", "UK", "EU", "UN", "NYC",
    "LA", "SF", "CEO", "CTO", "GPU", "CPU", "LLM", "PDF", "URL", "GPS", "ATM",
    "AM", "PM", "TV", "ID", "VIP", "OK", "DIY", "BGC", "HDB", "EZ", "SLOW",
}


class ValidationResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.info: list[str] = []
        self.audit: dict[str, Any] = {}

    def fail(self, check: str, msg: str) -> None:
        self.errors.append(f"[{check}] {msg}")

    def warn(self, check: str, msg: str) -> None:
        self.warnings.append(f"[{check}] {msg}")

    def ok(self, check: str, msg: str) -> None:
        self.info.append(f"[{check}] {msg}")

    @property
    def passed(self) -> bool:
        return len(self.errors) == 0


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------
def is_valid_font_binary(path: Path) -> bool:
    if not path.exists() or not path.is_file() or path.stat().st_size < 10_000:
        return False
    header = path.read_bytes()[:4]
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


def is_approved_serif(name: str) -> bool:
    low = name.strip().lower()
    return any(fam.lower() in low for fam in APPROVED_SERIF_FAMILIES)


def is_banned_font(name: str) -> bool:
    low = name.strip().lower()
    if is_approved_serif(low):
        return False
    return any(b in low for b in BANNED_FALLBACK_FONTS)


def is_synthetic_clip(name: str) -> bool:
    low = name.strip().lower()
    if not low:
        return True
    return any(pat in low for pat in SYNTHETIC_CLIP_PATTERNS)


def normalize_clip_key(source_str: str) -> str:
    """Normalize a clip path/name to its canonical basename for deduplication."""
    return Path(str(source_str).replace("\\", "/")).name


def detect_callback_tag(item: dict[str, Any]) -> bool:
    if item.get("callback") is True or item.get("is_callback") is True:
        return True
    tag = str(item.get("tag") or "").strip().upper()
    if tag == "CALLBACK":
        return True
    tags = item.get("tags")
    if isinstance(tags, list) and any(str(t).strip().upper() == "CALLBACK" for t in tags):
        return True
    for field in ("note", "director_note", "label", "role"):
        val = str(item.get(field) or "")
        if re.search(r"\bCALLBACK\b", val):
            return True
    return False


def is_cold_open_or_outro(act_name: str) -> bool:
    low = act_name.strip().lower().replace("_", " ")
    return ("cold open" in low) or ("outro" in low) or ("opening" in low) or ("closing" in low)


def extract_timeline_items(plan: dict[str, Any]) -> list[dict[str, Any]]:
    """Support both edit_plan.json ('segments') and final_edit_plan.json ('shots')."""
    if isinstance(plan.get("segments"), list):
        return plan["segments"]
    if isinstance(plan.get("shots"), list):
        return plan["shots"]
    return []


def is_editorial_motion_item(item: dict[str, Any]) -> bool:
    """Return True if a timeline item is a bespoke editorial motion-graphic sequence."""
    if item.get("is_editorial_motion") is True or bool(item.get("motion_archetype")):
        return True
    kind = str(item.get("type") or item.get("kind") or "").strip().lower()
    if kind in EDITORIAL_MOTION_TYPES:
        return True
    src = str(item.get("source") or item.get("clip") or item.get("motion_asset") or "").strip().lower().replace("\\", "/")
    if any(hint in src for hint in EDITORIAL_MOTION_PATH_HINTS):
        return True
    return False


def item_duration_sec(item: dict[str, Any]) -> float:
    if item.get("dur_sec") is not None:
        return max(0.0, float(item["dur_sec"]))
    if item.get("duration") is not None:
        return max(0.0, float(item["duration"]))
    if item.get("tl_start") is not None and item.get("tl_end") is not None:
        return max(0.0, float(item["tl_end"]) - float(item["tl_start"]))
    if item.get("in_sec") is not None and item.get("out_sec") is not None:
        return max(0.0, float(item["out_sec"]) - float(item["in_sec"]))
    return 0.0


# ---------------------------------------------------------------------------
# CHECK 1: DIRECTORY SCAFFOLDING & STEP 1 AUTO-SCRIPT DELIVERABLES
# ---------------------------------------------------------------------------
def check_scaffolding_and_blueprint(
    film_dir: Path | None,
    require_blueprint: bool,
    res: ValidationResult,
) -> None:
    if film_dir is None:
        return
    if not re.match(r"^film_\d+(?:_|$)", film_dir.name):
        res.warn(
            "SCAFFOLD",
            f"Directory '{film_dir.name}' does not match sequential 'film_XX' naming convention.",
        )

    required_dirs = ("raw_clips", "audio", "scripts", "subtitles", "project", "exports")
    missing = [d for d in required_dirs if not (film_dir / d).is_dir()]
    if missing:
        res.fail(
            "SCAFFOLD",
            f"Missing required film_XX subdirectories in {film_dir.name}/: {', '.join(missing)}. "
            f"Scaffold new projects via `python3 scripts/new_film.py`.",
        )
    else:
        res.ok("SCAFFOLD", f"Standard isolated layout verified in {film_dir.name}/.")

    # Mandatory Step 1 Auto-Script Deliverables (Rule 2): narration_script.md + production_blueprint.md
    narration_script = film_dir / "scripts" / "narration_script.md"
    prod_blueprint = film_dir / "scripts" / "production_blueprint.md"
    script_ok = narration_script.is_file() and narration_script.stat().st_size >= 100
    prod_bp_ok = prod_blueprint.is_file() and prod_blueprint.stat().st_size >= 100
    research_ok = False
    if prod_bp_ok:
        bp_text = prod_blueprint.read_text(encoding="utf-8", errors="ignore")
        research_ok = bool(re.search(r"\b(research|history|historical|context|authenticity|new lens)\b", bp_text, flags=re.IGNORECASE))

    res.audit["auto_script_deliverables"] = {
        "narration_script_present": script_ok,
        "production_blueprint_present": prod_bp_ok,
        "place_research_context_present": research_ok,
        "passed": script_ok and prod_bp_ok and research_ok,
    }

    if not script_ok:
        res.fail(
            "AUTO_SCRIPT",
            f"Missing or empty Step 1 voiceover script: {narration_script}. "
            f"Draft film_XX/scripts/narration_script.md via documentary-scriptwriting before recording/editing.",
        )
    if not prod_bp_ok:
        res.fail(
            "AUTO_SCRIPT",
            f"Missing or empty Step 1 director's blueprint: {prod_blueprint}. "
            f"Draft film_XX/scripts/production_blueprint.md (Research Dossier, acts, 3-Mode beats, pacing, and editorial motion roster) via documentary-scriptwriting.",
        )
    elif not research_ok:
        res.fail(
            "RESEARCH",
            f"{prod_blueprint.name} lacks a Verified Place Research / Historical Context & Authenticity section. "
            f"Research the place's real history, authenticity, and 'New Lens' personal reframing (Rule 2).",
        )
    if script_ok and prod_bp_ok and research_ok:
        res.ok(
            "AUTO_SCRIPT",
            "Step 1 auto-script deliverables & Place Research/Historical Context verified (narration_script.md + production_blueprint.md).",
        )

    bp = film_dir / "scripts" / "cinema_grammar_blueprint.md"
    if bp.is_file() and bp.stat().st_size > 100:
        res.ok("BLUEPRINT", f"Phase 0 Cinema Grammar Blueprint present: {bp.name}")
    elif require_blueprint:
        res.fail(
            "BLUEPRINT",
            f"Missing Phase 0 reference deconstruction blueprint: {bp}. "
            f"Analyze reference video frame-by-frame and save cinema_grammar_blueprint.md first.",
        )
    else:
        res.warn(
            "BLUEPRINT",
            f"No {bp.name} found (mandatory whenever a reference/inspiration video is provided).",
        )


# ---------------------------------------------------------------------------
# CHECK 2: ZERO CLIP RECYCLING & RUTHLESS CURATION (BEST SHOTS ONLY)
# ---------------------------------------------------------------------------
def check_clip_usage_and_recycling(
    plan: dict[str, Any],
    raw_dir: Path | None,
    manifest_path: Path | None,
    audit_out: Path | None,
    res: ValidationResult,
) -> None:
    items = extract_timeline_items(plan)
    if not items:
        res.fail("CLIPS", "Edit plan contains no 'segments' or 'shots'.")
        return

    # 1. Index 100% of raw media files in raw_clips/
    all_raw_files: list[str] = []
    usable_files: set[str] = set()
    unusable_files: set[str] = set()

    if raw_dir and raw_dir.is_dir():
        for p in sorted(raw_dir.rglob("*")):
            if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in ALL_RAW_MEDIA_EXTS:
                all_raw_files.append(p.name)
                usable_files.add(p.name)

    # Refine usable vs rejected from footage_manifest.json if provided
    if manifest_path and manifest_path.is_file():
        try:
            mf = json.loads(manifest_path.read_text(encoding="utf-8"))
            clips_list = mf.get("clips") if isinstance(mf, dict) else (mf if isinstance(mf, list) else [])
            for c in clips_list:
                if not isinstance(c, dict):
                    continue
                fname = normalize_clip_key(c.get("filename") or c.get("source") or c.get("path") or "")
                if not fname:
                    continue
                if fname not in usable_files and not all_raw_files:
                    all_raw_files.append(fname)
                    usable_files.add(fname)
                is_rejected = (
                    c.get("usable") is False
                    or c.get("rejected") is True
                    or str(c.get("status") or "").lower() in ("rejected", "unusable", "trash", "excluded")
                )
                if is_rejected:
                    usable_files.discard(fname)
                    unusable_files.add(fname)
        except Exception as exc:
            res.warn("CLIPS", f"Could not parse footage manifest {manifest_path}: {exc}")

    # 2. Track every clip usage across the timeline
    uses_by_clip: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for idx, item in enumerate(items, start=1):
        raw_src = str(item.get("source") or item.get("clip") or "").strip()
        if not raw_src or is_synthetic_clip(raw_src):
            continue
        # Skip generated editorial motion canvases (e.g. editorial_*.mp4, map_*.mp4) from raw clip recycling
        key = normalize_clip_key(raw_src)
        item_kind = str(item.get("type") or item.get("kind") or "").strip().lower()
        if item_kind in ("black", "title") or is_editorial_motion_item(item):
            continue
        uses_by_clip[key].append(
            {
                "index": idx,
                "id": str(item.get("id") or f"shot_{idx:03d}"),
                "act": str(item.get("act") or ""),
                "in_sec": item.get("in_sec", 0.0),
                "out_sec": item.get("out_sec"),
                "dur_sec": item.get("dur_sec"),
                "tagged_callback": detect_callback_tag(item),
                "raw_source": raw_src,
            }
        )

    duplicates: list[dict[str, Any]] = []
    tagged_callbacks: list[dict[str, Any]] = []

    for clip_name, entries in sorted(uses_by_clip.items()):
        if len(entries) <= 1:
            continue
        # Count extra occurrences beyond the first use
        extra_uses = entries[1:]
        for extra in extra_uses:
            if extra["tagged_callback"] and len(tagged_callbacks) == 0 and len(entries) == 2:
                # Valid candidate for the single permitted intentional thematic CALLBACK
                first_act = entries[0]["act"]
                second_act = extra["act"]
                if first_act and second_act and not (
                    is_cold_open_or_outro(first_act) and is_cold_open_or_outro(second_act)
                ):
                    res.warn(
                        "CLIPS",
                        f"Tagged CALLBACK '{clip_name}' connects '{first_act}' -> '{second_act}' "
                        f"(recommended strictly between Cold Open and Outro).",
                    )
                tagged_callbacks.append(
                    {
                        "clip": clip_name,
                        "first_use": entries[0],
                        "callback_use": extra,
                    }
                )
            else:
                reason = (
                    "Exceeds maximum 1 permitted CALLBACK across entire film"
                    if extra["tagged_callback"]
                    else "Untagged clip recycling (each clip may be used at most once)"
                )
                duplicates.append(
                    {
                        "clip": clip_name,
                        "total_uses": len(entries),
                        "offending_use": extra,
                        "reason": reason,
                    }
                )

    duplicate_count = len(duplicates)
    used_unique_all = set(uses_by_clip.keys())

    if usable_files:
        used_from_usable = used_unique_all & usable_files
        unused_usable = sorted(usable_files - used_unique_all)
        utilization_pct = round((len(used_from_usable) / len(usable_files)) * 100.0, 2)
    else:
        used_from_usable = used_unique_all
        unused_usable = []
        utilization_pct = 100.0 if used_unique_all else 0.0

    audit_payload = {
        "total_raw_files": len(all_raw_files),
        "total_usable_clips": len(usable_files),
        "unusable_excluded_clips": len(unusable_files),
        "unique_clips_used": len(used_from_usable) if usable_files else len(used_unique_all),
        "unique_sources_in_timeline": len(used_unique_all),
        "utilization_pct": utilization_pct,
        "curation_policy": "ruthless_best_shots_only",
        "duplicate_count": duplicate_count,
        "tagged_callbacks_count": len(tagged_callbacks),
        "tagged_callbacks": tagged_callbacks,
        "duplicates": duplicates,
        "unused_usable_clips": unused_usable,
        "passed": duplicate_count == 0,
    }
    res.audit["clip_usage_audit"] = audit_payload

    if audit_out is not None:
        audit_out.parent.mkdir(parents=True, exist_ok=True)
        audit_out.write_text(json.dumps(audit_payload, indent=2) + "\n", encoding="utf-8")
        res.ok("CLIPS", f"Wrote clip usage audit -> {audit_out}")

    if duplicate_count > 0:
        sample = ", ".join(f"{d['clip']} ({d['total_uses']}x)" for d in duplicates[:8])
        more = f" (+{duplicate_count - 8} more)" if duplicate_count > 8 else ""
        res.fail(
            "CLIPS",
            f"CLIP RECYCLING VIOLATION: duplicate_count={duplicate_count} (hard limit: 0, max 1 tagged CALLBACK). "
            f"Recycled clips: {sample}{more}.",
        )
    else:
        cb_note = f" (1 tagged CALLBACK: {tagged_callbacks[0]['clip']})" if tagged_callbacks else ""
        res.ok("CLIPS", f"Zero untagged clip recycling verified (duplicate_count == 0){cb_note}.")

    if usable_files:
        res.ok(
            "CLIPS",
            f"Ruthless curation active (best shots only, zero quota trap): "
            f"{len(used_from_usable)}/{len(usable_files)} usable clips curated ({utilization_pct:.1f}%).",
        )
    else:
        res.warn(
            "CLIPS",
            "No raw_clips/ files found on disk to compute curated footage summary (pass --raw-dir or --manifest).",
        )


# ---------------------------------------------------------------------------
# CHECK 3: ALL-OUT EDITORIAL MOTION DENSITY, ANTI-SLOP & DYNAMIC PACING CONTRAST
# ---------------------------------------------------------------------------
def check_editorial_craft(plan: dict[str, Any], res: ValidationResult) -> None:
    items = extract_timeline_items(plan)
    if not items:
        return

    slop_hits: list[str] = []
    push_in_count = 0
    muted_count = 0
    non_black_count = 0
    editorial_motion_items: list[dict[str, Any]] = []
    non_black_durations: list[float] = []
    total_dur = 0.0

    for idx, item in enumerate(items, start=1):
        seg_id = str(item.get("id") or f"shot_{idx:03d}")
        src = str(item.get("source") or item.get("clip") or "")
        dur = item_duration_sec(item)
        total_dur += dur
        is_black = str(item.get("type") or "").lower() == "black" or str(item.get("mode") or "").lower() == "black" or src.strip().lower() in ("__black__", "color=c=black")
        is_editorial = is_editorial_motion_item(item)

        if not is_black:
            non_black_count += 1
            if dur > 0.0:
                non_black_durations.append(dur)

        if is_editorial:
            editorial_motion_items.append({
                "id": seg_id,
                "archetype": str(item.get("motion_archetype") or item.get("type") or item.get("kind") or "editorial_motion"),
                "dur_sec": round(dur, 2),
                "source": src,
            })

        for banned_field in BANNED_AI_SLOP_FIELDS:
            val = item.get(banned_field)
            if val not in (None, False, "", {}, []):
                slop_hits.append(f"{seg_id}.{banned_field}")

        motion = str(item.get("motion") or "").strip().lower()
        if motion in ("slow_push_in", "zoom_spam", "1.07x_zoom", "punch_zoom_spam"):
            push_in_count += 1

        if not is_black and not is_editorial:
            if item.get("mute_source_audio") is True:
                muted_count += 1
            elif "nat_volume" in item and float(item["nat_volume"]) <= 0.0:
                muted_count += 1
            elif "nat_level" in item and float(item["nat_level"]) <= 0.0:
                muted_count += 1

    if slop_hits:
        res.fail(
            "CRAFT",
            f"BANNED AI-SLOP OVERLAYS DETECTED ({len(slop_hits)}): {', '.join(slop_hits[:8])}. "
            f"Generic location/date stamps, floating callout boxes, and template chapter cards are strictly forbidden. "
            f"Use bespoke editorial motion graphics instead.",
        )

    if push_in_count > 0:
        res.fail(
            "CRAFT",
            f"BANNED ZOOM SPAM DETECTED: {push_in_count} segment(s) use robotic 'slow_push_in' / punch-zoom spam. "
            f"Replace with motivated framing, 2.5D cutouts/parallax, or bespoke editorial motion.",
        )

    filmed_count = max(0, non_black_count - len(editorial_motion_items))
    if filmed_count > 0 and muted_count == filmed_count:
        res.fail(
            "CRAFT",
            "LAZY AUDIO EDITING VIOLATION: 100% of filmed raw clips have muted source audio. "
            "Never mute raw clips globally — weave cleaned nat sound + continuous scene ambience beds with J/L-cuts.",
        )
    elif filmed_count >= 5 and (muted_count / filmed_count) > 0.5:
        res.warn(
            "CRAFT",
            f"{muted_count}/{filmed_count} filmed clips have muted raw audio. Preserve authentic nat sound across scenes.",
        )

    if not slop_hits and push_in_count == 0 and not (filmed_count > 0 and muted_count == filmed_count):
        res.ok("CRAFT", "No banned AI-slop overlays, zoom spam, or global raw-audio muting detected.")

    # All-Out Editorial Motion-Graphics Density & Variety Check (Rule 4)
    effective_dur = float(plan.get("total_duration_sec") or total_dur)
    if effective_dur >= 480.0:
        min_editorial_required = max(4, int(effective_dur // 180))
    elif effective_dur >= 120.0:
        min_editorial_required = 3
    else:
        min_editorial_required = 1

    distinct_archetypes = sorted({m["archetype"].lower() for m in editorial_motion_items})
    history_explainers = [
        m for m in editorial_motion_items
        if (
            m["archetype"].lower().replace("-", "_") in HISTORY_EXPLAINER_ARCHETYPES
            or any(h in str(m.get("source") or "").lower() for h in ("history", "historical", "archival", "timeline", "evolution", "era_", "split", "diagram"))
        )
    ]
    back_to_back_same = 0
    for i in range(1, len(editorial_motion_items)):
        a_prev = editorial_motion_items[i - 1]["archetype"].lower()
        a_curr = editorial_motion_items[i]["archetype"].lower()
        if a_prev == a_curr and a_prev != "editorial_motion":
            back_to_back_same += 1

    res.audit["editorial_motion_density"] = {
        "total_duration_sec": round(effective_dur, 2),
        "editorial_motion_count": len(editorial_motion_items),
        "history_explainer_count": len(history_explainers),
        "min_required": min_editorial_required,
        "distinct_archetypes": distinct_archetypes,
        "back_to_back_repeats": back_to_back_same,
        "passed": len(editorial_motion_items) >= min_editorial_required,
    }

    if len(editorial_motion_items) < min_editorial_required:
        res.fail(
            "EDITORIAL_MOTION",
            f"INSUFFICIENT EDITORIAL MOTION GRAPHICS DENSITY: found {len(editorial_motion_items)} bespoke motion sequence(s) "
            f"for a {effective_dur/60:.1f}-min film (minimum required: {min_editorial_required}). "
            f"Do NOT hold back to 1-2 token graphics — weave varied editorial motion graphics across every act "
            f"(tag items with is_editorial_motion=true & motion_archetype).",
        )
    else:
        res.ok(
            "EDITORIAL_MOTION",
            f"All-out editorial motion density verified: {len(editorial_motion_items)} bespoke sequence(s) "
            f"(min {min_editorial_required}, history explainers={len(history_explainers)}, archetypes={', '.join(distinct_archetypes[:6])}).",
        )
    if effective_dur >= 180.0 and len(history_explainers) == 0:
        res.fail(
            "HISTORY_MOTION",
            f"MISSING HISTORICAL EXPLAINER ANIMATION: {effective_dur/60:.1f}-min documentary has 0 dedicated historical/context explainer sequences "
            f"(HistoricalTimeline, HistoricalMapEvolution, ArchivalDocumentReveal, PastVsPresentSplit, UrbanSystemExplainer, or CutoutHistoricalStaging). "
            f"Visualize researched place history with purpose-built editorial animations rather than wallpaper B-roll.",
        )
    elif history_explainers:
        res.ok(
            "HISTORY_MOTION",
            f"Historical/context explainer animations active: {len(history_explainers)} sequence(s) visualizing place history & systems.",
        )
    if back_to_back_same > 0:
        res.warn(
            "EDITORIAL_MOTION",
            f"Pattern Budget notice: {back_to_back_same} consecutive motion graphic pair(s) share the same archetype. Vary layouts across beats.",
        )

    # Dynamic ASL Pacing Contrast Check (Reject Monotonous Flat Pacing)
    if len(non_black_durations) >= 6:
        kinetic_cuts = sum(1 for d in non_black_durations if d <= 2.4)
        earned_holds = sum(1 for d in non_black_durations if d >= 4.2)
        mean_asl = statistics.fmean(non_black_durations)
        stdev_asl = statistics.pstdev(non_black_durations)
        pacing_ok = (kinetic_cuts >= 1) and (earned_holds >= 1) and (stdev_asl >= 0.70)
        res.audit["pacing_contrast"] = {
            "shot_count": len(non_black_durations),
            "mean_asl_sec": round(mean_asl, 2),
            "stdev_asl_sec": round(stdev_asl, 2),
            "min_shot_sec": round(min(non_black_durations), 2),
            "max_shot_sec": round(max(non_black_durations), 2),
            "kinetic_cuts_le_2_4s": kinetic_cuts,
            "earned_holds_ge_4_2s": earned_holds,
            "passed": pacing_ok,
        }
        if not pacing_ok:
            res.fail(
                "PACING",
                f"MONOTONOUS FLAT PACING VIOLATION: mean ASL={mean_asl:.2f}s, stdev={stdev_asl:.2f}s "
                f"(kinetic cuts <=2.4s: {kinetic_cuts}, earned holds >=4.2s: {earned_holds}). "
                f"Contrast kinetic 0.8s-2.2s beats with earned 4.5s-7.5s emotional holds.",
            )
        else:
            res.ok(
                "PACING",
                f"Dynamic ASL pacing contrast verified: mean={mean_asl:.2f}s, stdev={stdev_asl:.2f}s "
                f"({kinetic_cuts} kinetic cuts <=2.4s, {earned_holds} earned holds >=4.2s).",
            )


# ---------------------------------------------------------------------------
# CHECK 4: VERIFIED CINEMA SERIF FONT & SUBTITLE STYLING (ZERO FALLBACKS)
# ---------------------------------------------------------------------------
def discover_verified_fonts(fonts_dirs: list[Path]) -> list[tuple[Path, str]]:
    found: list[tuple[Path, str]] = []
    seen: set[Path] = set()
    for d in fonts_dirs:
        if not d or not d.is_dir():
            continue
        for ext in ("*.ttf", "*.otf"):
            for p in sorted(d.glob(ext)):
                rp = p.resolve()
                if rp in seen:
                    continue
                seen.add(rp)
                if not is_valid_font_binary(rp):
                    continue
                fam = query_font_family(rp)
                if is_approved_serif(fam) or is_approved_serif(rp.stem.replace("-", " ").replace("_", " ")):
                    found.append((rp, fam or rp.stem))
    return found


def parse_ass_file(ass_path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    text = ass_path.read_text(encoding="utf-8", errors="replace")
    meta: dict[str, Any] = {"play_res_x": 1920, "play_res_y": 1080, "styles": []}
    cues: list[dict[str, Any]] = []

    section = ""
    style_fields: list[str] = []
    event_fields: list[str] = []

    def parse_ass_time(ts: str) -> float:
        m = re.match(r"(\d+):(\d+):(\d+(?:\.\d+)?)", ts.strip())
        if not m:
            return 0.0
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line.lower()
            continue
        if section == "[script info]":
            if line.lower().startswith("playresx:"):
                meta["play_res_x"] = int(float(line.split(":", 1)[1].strip()))
            elif line.lower().startswith("playresy:"):
                meta["play_res_y"] = int(float(line.split(":", 1)[1].strip()))
        elif section == "[v4+ styles]":
            if line.lower().startswith("format:"):
                style_fields = [f.strip().lower() for f in line.split(":", 1)[1].split(",")]
            elif line.lower().startswith("style:"):
                vals = [v.strip() for v in line.split(":", 1)[1].split(",")]
                if style_fields and len(vals) >= len(style_fields):
                    meta["styles"].append(dict(zip(style_fields, vals)))
        elif section == "[events]":
            if line.lower().startswith("format:"):
                event_fields = [f.strip().lower() for f in line.split(":", 1)[1].split(",")]
            elif line.lower().startswith("dialogue:"):
                payload = line.split(":", 1)[1].strip()
                parts = payload.split(",", maxsplit=len(event_fields) - 1) if event_fields else payload.split(",", 9)
                if event_fields and len(parts) == len(event_fields):
                    row = dict(zip(event_fields, parts))
                    raw_txt = row.get("text", "")
                    clean_txt = re.sub(r"\{[^}]*\}", "", raw_txt).replace("\\N", " ").replace("\\n", " ")
                    cues.append(
                        {
                            "start": parse_ass_time(row.get("start", "0:00:00.00")),
                            "end": parse_ass_time(row.get("end", "0:00:00.00")),
                            "raw_text": raw_txt,
                            "clean_text": re.sub(r"\s+", " ", clean_txt).strip(),
                        }
                    )
    return meta, cues


def parse_srt_file(srt_path: Path) -> list[dict[str, Any]]:
    text = srt_path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    blocks = re.split(r"\n\s*\n", text.strip())
    cues: list[dict[str, Any]] = []

    def parse_srt_time(ts: str) -> float:
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", ts.strip())
        if not m:
            return 0.0
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000.0

    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        ts_idx = 1 if "-->" in lines[1] else (0 if "-->" in lines[0] else -1)
        if ts_idx == -1:
            continue
        t_parts = lines[ts_idx].split("-->")
        if len(t_parts) != 2:
            continue
        raw_txt = "\n".join(lines[ts_idx + 1 :])
        clean_txt = re.sub(r"<[^>]+>", "", raw_txt)
        clean_txt = re.sub(r"\s+", " ", clean_txt).strip()
        cues.append(
            {
                "start": parse_srt_time(t_parts[0]),
                "end": parse_srt_time(t_parts[1]),
                "raw_text": raw_txt,
                "clean_text": clean_txt,
            }
        )
    return cues


def check_fonts_and_subtitles(
    plan: dict[str, Any],
    film_dir: Path | None,
    fonts_dir: Path | None,
    sub_path: Path | None,
    render_script: Path | None,
    res: ValidationResult,
) -> list[dict[str, Any]]:
    search_dirs: list[Path] = []
    if fonts_dir:
        search_dirs.append(fonts_dir)
    if film_dir:
        search_dirs.append(film_dir / "project" / "fonts")
    search_dirs.append(SHARED_FONTS_DIR)

    # Also honor explicit plan subtitle config
    sub_cfg = plan.get("subtitles") if isinstance(plan.get("subtitles"), dict) else {}
    plan_font_file = sub_cfg.get("font_file") or plan.get("font_file")
    plan_fonts_dir = sub_cfg.get("fonts_dir") or plan.get("fonts_dir")
    plan_font_name = str(sub_cfg.get("font_name") or plan.get("font_name") or "").strip()

    if plan_fonts_dir:
        pfd = (ROOT / str(plan_fonts_dir)).resolve() if not Path(str(plan_fonts_dir)).is_absolute() else Path(str(plan_fonts_dir))
        search_dirs.insert(0, pfd)

    if plan_font_file:
        pff = (ROOT / str(plan_font_file)).resolve() if not Path(str(plan_font_file)).is_absolute() else Path(str(plan_font_file))
        if not is_valid_font_binary(pff):
            res.fail("FONT", f"Explicitly configured font_file is missing or invalid: {plan_font_file}")
        else:
            fam = query_font_family(pff)
            if fam and not is_approved_serif(fam):
                res.fail("FONT", f"Configured font_file '{pff.name}' resolves to non-approved font '{fam}'.")

    if plan_font_name:
        if is_banned_font(plan_font_name) or not is_approved_serif(plan_font_name):
            res.fail(
                "FONT",
                f"Edit plan specifies forbidden/unapproved subtitle font '{plan_font_name}'. "
                f"Must be one of: {', '.join(APPROVED_SERIF_FAMILIES)}.",
            )

    verified_fonts = discover_verified_fonts(search_dirs)
    if not verified_fonts:
        res.fail(
            "FONT",
            "No verified cinema serif .ttf/.otf file found in film_XX/project/fonts/ or assets/fonts/. "
            "Run `python3 tools/ensure_cinema_fonts.py` to install Cormorant Garamond / EB Garamond / Libre Baskerville.",
        )
    else:
        res.ok(
            "FONT",
            f"Verified cinema serif font file(s) present: {', '.join(p.name for p, _ in verified_fonts[:4])}",
        )

    # Scan render script if supplied for silent fallback risk
    if render_script and render_script.is_file():
        src_txt = render_script.read_text(encoding="utf-8", errors="replace")
        for banned in ("DejaVu Sans", "Arial", "Roboto", "Helvetica", "Liberation Sans"):
            if re.search(rf"FontName\s*=\s*{re.escape(banned)}", src_txt, flags=re.IGNORECASE):
                res.fail(
                    "FONT",
                    f"Render script {render_script.name} explicitly references banned sans-serif font '{banned}'.",
                )
        if ("subtitles=" in src_txt or "ass=" in src_txt) and "fontsdir" not in src_txt:
            res.fail(
                "FONT",
                f"Render script {render_script.name} invokes FFmpeg subtitles/ass filter WITHOUT explicit 'fontsdir=' "
                f"(risk of silent system font fallback).",
            )

    if sub_path is None:
        return []

    if not sub_path.is_file():
        res.fail("SUBTITLES", f"Subtitle file not found: {sub_path}")
        return []

    cues: list[dict[str, Any]] = []
    if sub_path.suffix.lower() == ".ass":
        meta, cues = parse_ass_file(sub_path)
        play_y = max(1, int(meta.get("play_res_y", 1080)))
        styles = meta.get("styles") or []
        if not styles:
            res.fail("SUBTITLES", f"{sub_path.name} has no [V4+ Styles] entries.")
        for st in styles:
            fname = st.get("fontname", "")
            if is_banned_font(fname) or not is_approved_serif(fname):
                res.fail(
                    "FONT",
                    f"{sub_path.name} style '{st.get('name')}' uses forbidden/unapproved font '{fname}'. "
                    f"Must explicitly use {', '.join(APPROVED_SERIF_FAMILIES)}.",
                )
            else:
                # Confirm a matching font binary actually exists in our verified font dirs!
                matched_bin = any(
                    fname.lower() in fam.lower() or fname.lower().replace(" ", "") in p.stem.lower()
                    for p, fam in verified_fonts
                )
                if not matched_bin:
                    res.fail(
                        "FONT",
                        f"{sub_path.name} requests '{fname}', but no matching .ttf/.otf binary was found in font dirs.",
                    )

            # Warm cinema off-white #F3EFE6 -> ASS BGR E6EFF3
            prim = st.get("primarycolour", "").upper()
            if "E6EFF3" not in prim:
                res.fail(
                    "SUBTITLES",
                    f"{sub_path.name} style '{st.get('name')}' PrimaryColour='{prim}' is not warm cinema off-white #F3EFE6 (&H00E6EFF3).",
                )

            # Scale (~3.3%-4.2% frame height; ideal 3.6%-4.0%)
            try:
                fsize = float(st.get("fontsize", "0"))
                pct = (fsize / play_y) * 100.0
                if pct < 3.0 or pct > 4.6:
                    res.fail(
                        "SUBTITLES",
                        f"{sub_path.name} Fontsize={fsize}px ({pct:.2f}% of {play_y}p) is outside theatrical subtitle scale (3.3%–4.2%).",
                    )
            except ValueError:
                res.fail("SUBTITLES", f"{sub_path.name} has non-numeric Fontsize.")

            # Clean frame: BorderStyle != 3 (no box), Outline <= 0.5 (no thick stroke), Shadow > 0
            try:
                bstyle = int(float(st.get("borderstyle", "1")))
                outline = float(st.get("outline", "0"))
                shadow = float(st.get("shadow", "0"))
                align = int(float(st.get("alignment", "2")))
                margin_v = float(st.get("marginv", "0"))
                if bstyle == 3:
                    res.fail("SUBTITLES", f"{sub_path.name} uses BorderStyle=3 (opaque background box is strictly banned).")
                if outline > 0.6:
                    res.fail("SUBTITLES", f"{sub_path.name} uses Outline={outline} (thick strokes/outlines are strictly banned).")
                if shadow <= 0.0:
                    res.fail("SUBTITLES", f"{sub_path.name} has Shadow={shadow} (soft diffused drop shadow is required).")
                if align != 2:
                    res.fail("SUBTITLES", f"{sub_path.name} Alignment={align} (must be 2 = bottom-center).")
                mv_pct = (margin_v / play_y) * 100.0
                if mv_pct < 6.0 or mv_pct > 13.0:
                    res.fail(
                        "SUBTITLES",
                        f"{sub_path.name} MarginV={margin_v}px ({mv_pct:.1f}% of {play_y}p) is outside bottom safe zone (target 8%–10%).",
                    )
            except ValueError:
                res.fail("SUBTITLES", f"{sub_path.name} contains invalid numeric style fields.")

        # Check dialogue events for karaoke/bounce/all-caps/>2 lines
        karaoke_hits = 0
        allcaps_hits: list[str] = []
        too_many_lines = 0
        for c in cues:
            raw = c["raw_text"]
            if re.search(r"\\(k|kf|ko|K|move|fscx|fscy)\b", raw):
                karaoke_hits += 1
            if raw.count("\\N") + raw.count("\\n") > 1:
                too_many_lines += 1
            words = re.findall(r"[A-Za-z]+", c["clean_text"])
            if len(words) >= 3:
                non_acro = [w for w in words if w not in ALLOWED_ALLCAPS_WORDS]
                if non_acro and all(w.isupper() for w in non_acro):
                    allcaps_hits.append(c["clean_text"][:50])

        if karaoke_hits:
            res.fail("SUBTITLES", f"{sub_path.name} contains {karaoke_hits} cue(s) with banned karaoke/bounce animation tags.")
        if too_many_lines:
            res.warn("SUBTITLES", f"{sub_path.name} has {too_many_lines} cue(s) exceeding max 2 balanced lines.")
        if allcaps_hits:
            res.fail(
                "SUBTITLES",
                f"{sub_path.name} contains {len(allcaps_hits)} ALL-CAPS cue(s) (sentence case required): '{allcaps_hits[0]}'",
            )

        # Check zero subtitles during silent [CINEMA HOLD] / breathing_room / black windows
        items = extract_timeline_items(plan)
        silent_windows: list[tuple[float, float, str]] = []
        cursor = 0.0
        for idx, item in enumerate(items, start=1):
            t0 = float(item.get("tl_start", item.get("timeline_start", cursor)))
            if "tl_end" in item or "timeline_end" in item:
                t1 = float(item.get("tl_end", item.get("timeline_end")))
            elif "dur_sec" in item:
                t1 = t0 + float(item["dur_sec"])
            elif "in_sec" in item and "out_sec" in item:
                t1 = t0 + max(0.0, float(item["out_sec"]) - float(item["in_sec"]))
            else:
                t1 = t0
            cursor = t1
            kind = str(item.get("type") or "").lower()
            is_live_talk = item.get("has_dialogue") is True or item.get("live_talk") is True
            if kind in ("hold", "black") or item.get("breathing_room") is True or is_live_talk:
                silent_windows.append((t0, t1, str(item.get("id") or f"shot_{idx:03d}")))

        overlap_hits = 0
        for c in cues:
            for w0, w1, wid in silent_windows:
                # Allow tiny 0.25s tail fade tolerance
                if min(c["end"], w1) - max(c["start"], w0) > 0.30:
                    overlap_hits += 1
                    break
        if overlap_hits:
            res.fail(
                "SUBTITLES",
                f"{sub_path.name} has {overlap_hits} studio VO subtitle cue(s) overlapping silent [CINEMA HOLD] / black / breathing_room / live in-camera talk segments.",
            )
        else:
            res.ok("SUBTITLES", f"Validated {len(cues)} ASS cues & cinema serif styling ({sub_path.name}).")

    elif sub_path.suffix.lower() == ".srt":
        cues = parse_srt_file(sub_path)
        allcaps_hits = []
        for c in cues:
            words = re.findall(r"[A-Za-z]+", c["clean_text"])
            if len(words) >= 3:
                non_acro = [w for w in words if w not in ALLOWED_ALLCAPS_WORDS]
                if non_acro and all(w.isupper() for w in non_acro):
                    allcaps_hits.append(c["clean_text"][:50])
        if allcaps_hits:
            res.fail("SUBTITLES", f"{sub_path.name} contains ALL-CAPS cue(s): '{allcaps_hits[0]}'")
        res.ok("SUBTITLES", f"Parsed {len(cues)} SRT cues ({sub_path.name}).")
    else:
        res.fail("SUBTITLES", f"Unsupported subtitle format '{sub_path.suffix}' (expected .ass or .srt).")

    return cues


# ---------------------------------------------------------------------------
# CHECK 5: STRICT CAPTION LOCK (WORD-FOR-WORD SCRIPT DIFF)
# ---------------------------------------------------------------------------
def extract_script_spoken_text(script_path: Path) -> str:
    raw = script_path.read_text(encoding="utf-8", errors="replace")
    # Strip YAML frontmatter if present
    raw = re.sub(r"^---\n.*?\n---\n", "", raw, flags=re.DOTALL)

    lines = raw.splitlines()
    # If script uses explicit `> **VO:** "..."` voiceover quote lines, extract only those!
    vo_quote_lines = [
        re.sub(r'^\s*>\s*\*?\*?VO:\*?\*?\s*', "", ln).strip().strip('"').strip("“”")
        for ln in lines
        if re.match(r"^\s*>\s*\*?\*?VO:\*?\*?\s*", ln)
    ]
    if vo_quote_lines:
        return "\n".join(vo_quote_lines)

    kept: list[str] = []
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        # Skip markdown headers, horizontal rules, metadata bullets, pure stage directions
        if s.startswith("#") or re.match(r"^[-*_]{3,}$", s):
            continue
        if re.match(r"^[-*]\s+\*\*[^*]+:\*\*", s):
            continue
        if re.match(r"^\[[^\]]+\]\s*$", s):
            continue
        if re.match(r"^\*?\[[^\]]+\]\*?(\s*—.*)?$", s):
            continue
        if re.match(r"^\*\([^)]+\)\*$", s) or re.match(r"^_\([^)]+\)_$", s):
            continue
        if s.startswith(">"):
            # Skip director meta-notes inside blockquotes unless they look like narration
            inner = s.lstrip(">").strip()
            if re.match(r"^\*\*(Note|Director|Delivery|Tone|Target|Format)", inner, flags=re.IGNORECASE):
                continue
            s = inner
        # Remove inline bracketed stage cues like [CINEMA HOLD — 5s] or [PAUSE]
        s = re.sub(r"\[[^\]]+\]", " ", s)
        # Strip markdown bold/italic wrappers
        s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
        s = re.sub(r"\*([^*]+)\*", r"\1", s)
        s = re.sub(r"_([^_]+)_", r"\1", s)
        if s.strip():
            kept.append(s.strip())

    return "\n".join(kept)


def tokenize_strict_words(text: str) -> list[str]:
    # Normalize smart punctuation and dashes to canonical ASCII equivalents
    t = (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2014", " ")
        .replace("\u2013", " ")
        .replace("...", " ")
        .replace("\u2026", " ")
    )
    # Keep apostrophes inside contractions and hyphens inside hyphenated words
    raw_tokens = re.findall(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*", t)
    return raw_tokens


def check_caption_lock(
    script_path: Path | None,
    cues: list[dict[str, Any]],
    res: ValidationResult,
) -> None:
    if script_path is None:
        return
    if not script_path.is_file():
        res.fail("CAPTION_LOCK", f"Locked reference script not found: {script_path}")
        return
    if not cues:
        res.fail("CAPTION_LOCK", "No subtitle cues available to diff against locked reference script.")
        return

    script_text = extract_script_spoken_text(script_path)
    sub_text = " ".join(c["clean_text"] for c in cues)

    script_words = tokenize_strict_words(script_text)
    sub_words = tokenize_strict_words(sub_text)

    if not script_words:
        res.fail("CAPTION_LOCK", f"Extracted 0 spoken words from reference script {script_path.name}.")
        return

    # Case-insensitive sequence match first for alignment, then verify exact spelling & proper nouns
    sw_low = [w.lower() for w in script_words]
    cw_low = [w.lower() for w in sub_words]

    matcher = difflib.SequenceMatcher(a=sw_low, b=cw_low, autojunk=False)
    mismatches: list[str] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            # Also check exact proper-noun capitalization mismatches (e.g. SuperAI vs Superai, EDSA vs Edsa)
            for k in range(i2 - i1):
                w_ref = script_words[i1 + k]
                w_sub = sub_words[j1 + k]
                # If reference has internal caps or all-caps (proper noun/acronym), enforce exact case!
                has_special_case = (any(ch.isupper() for ch in w_ref[1:]) or (len(w_ref) >= 2 and w_ref.isupper()))
                if has_special_case and w_ref != w_sub:
                    mismatches.append(f"PROPER NOUN CASE: expected '{w_ref}' got '{w_sub}'")
        elif tag == "replace":
            ref_seg = " ".join(script_words[i1:i2])
            sub_seg = " ".join(sub_words[j1:j2])
            mismatches.append(f"REPLACED: script='{ref_seg}' vs subs='{sub_seg}'")
        elif tag == "delete":
            ref_seg = " ".join(script_words[i1:i2])
            mismatches.append(f"MISSING IN SUBS: '{ref_seg}'")
        elif tag == "insert":
            sub_seg = " ".join(sub_words[j1:j2])
            mismatches.append(f"INVENTED/EXTRA IN SUBS: '{sub_seg}'")

    similarity_pct = round(matcher.ratio() * 100.0, 2)
    res.audit["caption_lock"] = {
        "script_path": str(script_path),
        "script_word_count": len(script_words),
        "subtitle_word_count": len(sub_words),
        "word_match_pct": similarity_pct,
        "mismatch_count": len(mismatches),
        "mismatches_sample": mismatches[:15],
        "passed": len(mismatches) == 0,
    }

    if mismatches:
        preview = " | ".join(mismatches[:5])
        more = f" (+{len(mismatches) - 5} more)" if len(mismatches) > 5 else ""
        res.fail(
            "CAPTION_LOCK",
            f"SUBTITLE TEXT DEVIATES FROM LOCKED SCRIPT ({len(mismatches)} diff(s), match={similarity_pct:.2f}%): "
            f"{preview}{more}. Subtitles MUST match the approved script word-for-word.",
        )
    else:
        res.ok(
            "CAPTION_LOCK",
            f"100% word-for-word caption lock verified ({len(script_words)} words match {script_path.name}).",
        )


# ---------------------------------------------------------------------------
# CHECK 6: BROADCAST AUDIO LOUDNESS MASTER (-14 LUFS +/- 1.0, <= -1.0 dBTP)
# ---------------------------------------------------------------------------
def measure_audio_loudness(media_path: Path) -> tuple[float, float]:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg binary not found in PATH")
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        str(media_path),
        "-vn",
        "-af",
        "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg loudnorm measurement failed: {proc.stderr[-400:]}")
    # Extract the last JSON object printed by loudnorm in stderr
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, flags=re.DOTALL)
    if not matches:
        raise RuntimeError("Could not parse loudnorm JSON telemetry from FFmpeg output.")
    data = json.loads(matches[-1])
    input_i = float(data["input_i"])
    input_tp = float(data["input_tp"])
    return input_i, input_tp


def check_audio_loudness(
    audio_path: Path | None,
    plan: dict[str, Any],
    require_audio: bool,
    res: ValidationResult,
) -> None:
    if audio_path is not None:
        if not audio_path.is_file():
            res.fail("AUDIO", f"Audio/master media file not found: {audio_path}")
            return
        try:
            lufs, true_peak = measure_audio_loudness(audio_path)
        except Exception as exc:
            res.fail("AUDIO", f"Failed measuring loudness on {audio_path.name}: {exc}")
            return

        lufs_ok = -15.0 <= lufs <= -13.0
        tp_ok = true_peak <= -1.0
        res.audit["audio_master"] = {
            "path": str(audio_path),
            "integrated_lufs": round(lufs, 2),
            "target_lufs": -14.0,
            "tolerance_lufs": 1.0,
            "true_peak_dbtp": round(true_peak, 2),
            "max_true_peak_dbtp": -1.0,
            "passed": lufs_ok and tp_ok,
        }
        if not lufs_ok:
            res.fail(
                "AUDIO",
                f"AUDIO LOUDNESS FAILURE on {audio_path.name}: Integrated={lufs:.2f} LUFS "
                f"(required: -14.0 LUFS ± 1.0, i.e., -15.0 to -13.0 LUFS).",
            )
        if not tp_ok:
            res.fail(
                "AUDIO",
                f"TRUE PEAK FAILURE on {audio_path.name}: True Peak={true_peak:.2f} dBTP "
                f"(exceeds -1.0 dBTP ceiling).",
            )
        if lufs_ok and tp_ok:
            res.ok(
                "AUDIO",
                f"Broadcast audio master passed: {lufs:.2f} LUFS, {true_peak:.2f} dBTP ({audio_path.name}).",
            )
        return

    # No audio file supplied yet (pre-mix validation): verify config targets if present
    audio_cfg = plan.get("audio_master") if isinstance(plan.get("audio_master"), dict) else {}
    if audio_cfg:
        cfg_lufs = float(audio_cfg.get("target_lufs", -14.0))
        cfg_tp = float(audio_cfg.get("true_peak_dbtp", -1.0))
        if not (-15.0 <= cfg_lufs <= -13.0) or cfg_tp > -1.0:
            res.fail(
                "AUDIO",
                f"Edit plan audio_master target ({cfg_lufs} LUFS / {cfg_tp} dBTP) violates -14 LUFS / -1.0 dBTP standard.",
            )
        else:
            res.ok("AUDIO", f"Edit plan audio_master targets compliant ({cfg_lufs} LUFS / {cfg_tp} dBTP).")
    elif require_audio:
        res.fail(
            "AUDIO",
            "No mastered audio/video file provided for mandatory -14 LUFS / -1.0 dBTP loudness verification (pass --audio <file>).",
        )
    else:
        res.warn(
            "AUDIO",
            "No --audio master supplied yet; run validator again with --audio <master.wav|final.mp4> before final delivery.",
        )


# ---------------------------------------------------------------------------
# CHECK 7: PRE-RENDER PREVIEW FRAMES SIGN-OFF GATE
# ---------------------------------------------------------------------------
def check_preview_frames(film_dir: Path | None, require_previews: bool, res: ValidationResult) -> None:
    if not require_previews:
        return
    if film_dir is None:
        res.fail("PREVIEWS", "--require-previews requires --film-dir.")
        return

    candidates: list[Path] = []
    for sub in (film_dir / "exports", film_dir / "project" / "qc"):
        if sub.is_dir():
            for ext in ("*.jpg", "*.jpeg", "*.png"):
                candidates.extend(sorted(sub.glob(ext)))

    if len(candidates) < 2:
        res.fail(
            "PREVIEWS",
            f"Found only {len(candidates)} preview still frame(s) in exports/ or project/qc/. "
            f"Must render and present at least 2 preview frames (1 dialogue serif subtitle frame + 1 editorial motion frame) before full render.",
        )
    else:
        res.ok(
            "PREVIEWS",
            f"Found {len(candidates)} preview/QC still frame(s): {', '.join(p.name for p in candidates[:4])}",
        )


# ---------------------------------------------------------------------------
# CHECK 8: DOCUMENTARY BREATHING RATIO & 3-MODE ARCHITECTURE
# ---------------------------------------------------------------------------
def check_documentary_breathing(
    plan: dict[str, Any],
    cues: list[dict[str, Any]],
    res: ValidationResult,
) -> None:
    """Verify ~45-55% VO vs ~45-55% non-VO living documentary space (Mode A/B/C)."""
    segments = plan.get("shots") or plan.get("segments") or []
    if not isinstance(segments, list) or not segments:
        return

    total_dur = float(plan.get("total_duration_sec") or 0.0)
    if total_dur <= 0.0:
        total_dur = sum(float(s.get("dur_sec") or s.get("duration") or 0.0) for s in segments if isinstance(s, dict))
    if total_dur <= 0.0:
        return

    mode_totals: dict[str, float] = {}
    vo_dur = 0.0
    non_vo_dur = 0.0
    live_talk_count = 0
    live_talk_dur = 0.0
    live_talk_violations: list[str] = []
    for idx, s in enumerate(segments, 1):
        if not isinstance(s, dict):
            continue
        d = float(s.get("dur_sec") or s.get("duration") or 0.0)
        m = str(s.get("mode") or s.get("type") or "").strip().lower()
        is_live = s.get("has_dialogue") is True or s.get("live_talk") is True
        if is_live:
            live_talk_count += 1
            live_talk_dur += d
            sid = str(s.get("id") or f"shot_{idx:03d}")
            if m in ("mode_c_vo", "vo", "narration"):
                live_talk_violations.append(f"{sid} tagged '{m}' (must give non-VO space in mode_a_verite)")
            if s.get("mute_source_audio") is True or ("nat_volume" in s and float(s["nat_volume"]) <= 0.0) or ("nat_level" in s and float(s["nat_level"]) <= 0.0):
                live_talk_violations.append(f"{sid} has muted source audio")
        if m:
            mode_totals[m] = mode_totals.get(m, 0.0) + d
        if m in ("mode_c_vo", "vo", "narration"):
            vo_dur += d
        else:
            non_vo_dur += d

    # Cross-check actual subtitle cue coverage when cues exist
    cue_span = sum(max(0.0, float(c.get("end", 0.0)) - float(c.get("start", 0.0))) for c in cues) if cues else 0.0
    effective_vo_pct = (vo_dur / total_dur) * 100.0 if vo_dur > 0 else (cue_span / total_dur) * 100.0
    breathing_pct = max(0.0, 100.0 - effective_vo_pct)

    has_modes = any(k.startswith("mode_") for k in mode_totals)
    res.audit["documentary_breathing"] = {
        "total_duration_sec": round(total_dur, 2),
        "vo_coverage_pct": round(effective_vo_pct, 2),
        "living_space_pct": round(breathing_pct, 2),
        "mode_breakdown_sec": {k: round(v, 2) for k, v in sorted(mode_totals.items())},
        "live_talk_count": live_talk_count,
        "live_talk_duration_sec": round(live_talk_dur, 2),
        "subtitle_active_sec": round(cue_span, 2),
        "three_mode_tagged": has_modes,
    }
    if live_talk_violations:
        res.fail(
            "LIVE_TALK",
            f"LIVE IN-CAMERA TALK PROTECTION VIOLATION: {' | '.join(live_talk_violations[:6])}. "
            f"Curated substantial live-talk clips MUST remain unmuted in mode_a_verite with ZERO overlapping studio VO.",
        )
    elif live_talk_count > 0:
        res.ok(
            "LIVE_TALK",
            f"Substantial live in-camera talk protected: {live_talk_count} clip(s) ({live_talk_dur:.1f}s) given dedicated non-VO space.",
        )

    if effective_vo_pct > 68.0:
        res.fail(
            "BREATHING",
            f"WALL-TO-WALL VO VIOLATION: VO coverage is {effective_vo_pct:.1f}% (living space={breathing_pct:.1f}% < 32%). "
            f"Alternate Mode A Verite + Mode B Musical + Mode C VO targeting ~35%-48% non-VO living space.",
        )
    elif effective_vo_pct > 65.0:
        res.warn(
            "BREATHING",
            f"VO coverage is {effective_vo_pct:.1f}% (living space={breathing_pct:.1f}%). "
            f"Target documentary breathing ratio: ~35%-48% non-VO living space (Mode A verite + Mode B musical).",
        )
    elif 35.0 <= effective_vo_pct <= 65.0:
        res.ok(
            "BREATHING",
            f"Documentary breathing ratio passed: {effective_vo_pct:.1f}% VO / {breathing_pct:.1f}% living space (total {total_dur/60:.2f} min).",
        )
    else:
        res.ok(
            "BREATHING",
            f"Documentary breathing ratio recorded: {effective_vo_pct:.1f}% VO / {breathing_pct:.1f}% living space.",
        )

    if has_modes:
        missing = [m for m in ("mode_a_verite", "mode_b_musical", "mode_c_vo") if mode_totals.get(m, 0.0) <= 0.0]
        if missing:
            res.fail("BREATHING", f"3-MODE ARCHITECTURE VIOLATION: timeline missing required mode(s): {', '.join(missing)}.")
        else:
            res.ok(
                "BREATHING",
                f"3-Mode architecture active: Mode A verite={mode_totals['mode_a_verite']:.1f}s | "
                f"Mode B musical={mode_totals['mode_b_musical']:.1f}s | Mode C VO={mode_totals['mode_c_vo']:.1f}s.",
            )


# ---------------------------------------------------------------------------
# CHECK 9: STRICT LOCATION & VISUAL CONTEXT ALIGNMENT (RULE 10 — 100% VERIFIED)
# ---------------------------------------------------------------------------
def check_location_alignment(plan: dict[str, Any], res: ValidationResult) -> None:
    """Enforce exact location_tag == expected_location & visual_verified == true across 100% of filmed shots."""
    segments = plan.get("shots") or plan.get("segments") or []
    if not isinstance(segments, list) or not segments:
        return

    filmed_total = 0
    tagged = 0
    untagged: list[str] = []
    unverified: list[str] = []
    mismatched: list[str] = []
    for i, s in enumerate(segments, 1):
        if not isinstance(s, dict):
            continue
        clip = str(s.get("clip") or s.get("source") or "").strip()
        if clip.lower() in ("__black__", "", "color=c=black") or str(s.get("mode") or "").lower() == "black" or str(s.get("type") or "").lower() == "black":
            continue
        if is_editorial_motion_item(s):
            continue
        filmed_total += 1
        loc = str(s.get("location_tag") or "").strip()
        exp = str(s.get("expected_location") or "").strip()
        if not loc or not exp:
            untagged.append(f"shot {i} ({Path(clip).name})")
        else:
            tagged += 1
            if loc != exp:
                mismatched.append(f"shot {i} ({Path(clip).name}): got '{loc}' != expected '{exp}'")
            if s.get("visual_verified") is not True:
                unverified.append(f"shot {i} ({Path(clip).name})")

    res.audit["location_alignment"] = {
        "filmed_shots_total": filmed_total,
        "tagged_shots": tagged,
        "untagged_count": len(untagged),
        "mismatch_count": len(mismatched),
        "unverified_count": len(unverified),
        "untagged_sample": untagged[:10],
        "mismatches_sample": mismatched[:10],
        "passed": len(untagged) == 0 and len(mismatched) == 0 and len(unverified) == 0,
    }

    if filmed_total == 0:
        return
    if untagged:
        res.fail(
            "LOCATION",
            f"RULE 10 MISSING LOCATION TAGS ({len(untagged)}/{filmed_total} filmed shot(s)): {', '.join(untagged[:6])}. "
            f"Every filmed shot MUST carry dual-verified location_tag, expected_location, and visual_verified=true.",
        )
    if mismatched:
        res.fail(
            "LOCATION",
            f"LOCATION MISMATCH VIOLATION ({len(mismatched)} shot(s)): {' | '.join(mismatched[:5])}",
        )
    if unverified:
        res.fail(
            "LOCATION",
            f"UNVERIFIED VISUAL ALIGNMENT ({len(unverified)} shot(s)): {', '.join(unverified[:6])} missing visual_verified=true.",
        )
    if not untagged and not mismatched and not unverified:
        res.ok(
            "LOCATION",
            f"100% strict Rule 10 location & visual context alignment verified across {tagged}/{filmed_total} filmed shot(s) (0 mismatches).",
        )


# ---------------------------------------------------------------------------
# CHECK 10: POST-ASSEMBLY VO RE-TRANSCRIPTION & DUPLICATE-TAKE DETECTOR
# ---------------------------------------------------------------------------
def _script_allowed_repeat_ngrams(script_path: Path | None, n: int = 4) -> set[tuple[str, ...]]:
    """Return n-grams that legitimately repeat within ~45 words in the locked script."""
    if not script_path or not script_path.is_file():
        return set()
    words = [w.lower() for w in tokenize_strict_words(extract_script_spoken_text(script_path))]
    allowed: set[tuple[str, ...]] = set()
    last_pos: dict[tuple[str, ...], int] = {}
    for i in range(len(words) - n + 1):
        ng = tuple(words[i : i + n])
        if ng in last_pos and (i - last_pos[ng]) <= 60:
            allowed.add(ng)
        last_pos[ng] = i
    return allowed


def check_vo_duplicate_takes(
    vo_master: Path | None,
    vo_transcript: Path | None,
    script_path: Path | None,
    film_dir: Path | None,
    res: ValidationResult,
) -> None:
    if vo_master is None and vo_transcript is None:
        return
    if vo_master is not None and not vo_master.is_file():
        res.fail("VO_CLEAN", f"Standalone cleaned VO master missing: {vo_master}")
        return
    if film_dir is not None and vo_master is not None:
        audit_md = film_dir / "project" / "qc" / "vo_cleanup_audit.md"
        if not audit_md.is_file() or audit_md.stat().st_size < 40:
            res.fail(
                "VO_CLEAN",
                f"Missing VO cleanup audit log: {audit_md}. Must list removed retakes/mistakes with raw timestamps.",
            )
    if vo_transcript is None or not vo_transcript.is_file():
        res.fail(
            "VO_CLEAN",
            "Missing post-cleanup re-transcription JSON (--vo-transcript). "
            "Must re-transcribe vo_master.wav after assembly to prove 0 retakes/repeated sentences.",
        )
        return

    try:
        tr = json.loads(vo_transcript.read_text(encoding="utf-8"))
    except Exception as exc:
        res.fail("VO_CLEAN", f"Invalid VO transcript JSON {vo_transcript}: {exc}")
        return

    segs = tr.get("segments") or []
    if not segs:
        res.fail("VO_CLEAN", f"VO transcript {vo_transcript.name} contains 0 segments.")
        return

    # Flatten words with timestamps
    words: list[dict[str, Any]] = []
    for s in segs:
        sw = s.get("words") or []
        if sw:
            for w in sw:
                toks = tokenize_strict_words(str(w.get("word") or ""))
                for tok in toks:
                    words.append({
                        "w": tok.lower(),
                        "raw": tok,
                        "start": float(w.get("start", s.get("start", 0.0))),
                        "end": float(w.get("end", s.get("end", 0.0))),
                    })
        else:
            toks = tokenize_strict_words(str(s.get("text") or ""))
            st = float(s.get("start", 0.0))
            en = float(s.get("end", st + 0.1))
            step = max(0.01, (en - st) / max(1, len(toks)))
            for k, tok in enumerate(toks):
                words.append({"w": tok.lower(), "raw": tok, "start": st + k * step, "end": st + (k + 1) * step})

    # 1. Duplicate 4+ word n-grams back-to-back or within 15 seconds
    allowed_ng = _script_allowed_repeat_ngrams(script_path, n=4)
    dup_ngrams: list[dict[str, Any]] = []
    last_seen: dict[tuple[str, ...], tuple[int, float]] = {}
    for i in range(len(words) - 3):
        ng = tuple(words[i + k]["w"] for k in range(4))
        t_now = words[i]["start"]
        if ng in last_seen:
            prev_i, prev_t = last_seen[ng]
            # Avoid double-counting overlapping n-grams of the same repeated phrase
            if (i - prev_i) >= 4 and (t_now - prev_t) <= 15.0 and ng not in allowed_ng:
                if not dup_ngrams or (t_now - dup_ngrams[-1]["t2"]) > 2.5:
                    dup_ngrams.append({
                        "ngram": " ".join(ng),
                        "t1": round(prev_t, 2),
                        "t2": round(t_now, 2),
                    })
        last_seen[ng] = (i, t_now)

    # 2. Repeated sentences (high similarity within 20s)
    repeated_sentences: list[dict[str, Any]] = []
    sent_entries: list[tuple[float, float, list[str], str]] = []
    for s in segs:
        txt = str(s.get("text") or "").strip()
        toks = [t.lower() for t in tokenize_strict_words(txt)]
        if len(toks) >= 4:
            sent_entries.append((float(s.get("start", 0.0)), float(s.get("end", 0.0)), toks, txt))
    for idx in range(1, len(sent_entries)):
        st, en, toks, txt = sent_entries[idx]
        for j in range(max(0, idx - 4), idx):
            pst, pen, ptoks, ptxt = sent_entries[j]
            if st - pen > 20.0:
                continue
            ratio = difflib.SequenceMatcher(a=ptoks, b=toks, autojunk=False).ratio()
            if ratio >= 0.80:
                repeated_sentences.append({
                    "t1": round(pst, 2),
                    "t2": round(st, 2),
                    "ratio": round(ratio, 3),
                    "a": ptxt[:80],
                    "b": txt[:80],
                })
                break

    # 3. False starts (2-5 word chunk restarted with same first 2 words within 8s)
    false_starts: list[dict[str, Any]] = []
    for i in range(len(words) - 5):
        bg = (words[i]["w"], words[i + 1]["w"])
        if bg[0] in ("i", "the", "a", "and", "to", "in", "it", "you", "we") and bg[1] in ("was", "had", "is", "are", "don't", "didn't", "it's"):
            pass
        for gap in (2, 3, 4, 5):
            j = i + gap
            if j + 2 <= len(words) and (words[j]["w"], words[j + 1]["w"]) == bg:
                if (words[j]["start"] - words[i]["start"]) <= 8.0:
                    # Confirm it's not a legit script phrase
                    snippet_3 = tuple(words[i + k]["w"] for k in range(min(4, gap)))
                    if len(snippet_3) >= 2 and not any(
                        words[i + k]["w"] != words[j + k]["w"] for k in range(2)
                    ):
                        # Require 3-word match or very tight <= 2.5s restart with same 2 words
                        same3 = (j + 3 <= len(words) and words[i + 2]["w"] == words[j + 2]["w"])
                        if same3 or (gap <= 3 and (words[j]["start"] - words[i]["end"]) <= 2.5 and words[i]["w"] not in ("and", "or", "no", "so")):
                            cand_ng = " ".join(words[k]["w"] for k in range(i, min(len(words), j + 3)))
                            if not false_starts or (words[i]["start"] - false_starts[-1]["t1"]) > 2.5:
                                false_starts.append({
                                    "t1": round(words[i]["start"], 2),
                                    "t2": round(words[j]["start"], 2),
                                    "phrase": cand_ng,
                                })
                            break

    # Exclude any false_start whose 3-word phrase legitimately repeats within 20 words in script
    if script_path and script_path.is_file():
        sw = [w.lower() for w in tokenize_strict_words(extract_script_spoken_text(script_path))]
        allowed_fs = set()
        for i in range(len(sw) - 2):
            bg = (sw[i], sw[i + 1])
            for gap in (2, 3, 4, 5):
                if i + gap + 1 < len(sw) and (sw[i + gap], sw[i + gap + 1]) == bg:
                    allowed_fs.add(" ".join(sw[i : i + gap + 2]))
        false_starts = [fs for fs in false_starts if not any(fs["phrase"].startswith(a) or a in fs["phrase"] for a in allowed_fs)]

    res.audit["vo_cleanup"] = {
        "vo_master": str(vo_master) if vo_master else None,
        "vo_transcript": str(vo_transcript),
        "transcribed_word_count": len(words),
        "repeated_sentence_count": len(repeated_sentences),
        "false_start_count": len(false_starts),
        "duplicate_4gram_count": len(dup_ngrams),
        "repeated_sentences": repeated_sentences[:10],
        "false_starts": false_starts[:10],
        "duplicate_4grams": dup_ngrams[:10],
        "passed": len(repeated_sentences) == 0 and len(false_starts) == 0 and len(dup_ngrams) == 0,
    }

    if repeated_sentences or false_starts or dup_ngrams:
        parts = []
        if repeated_sentences:
            parts.append(f"repeated_sentence_count={len(repeated_sentences)} ({repeated_sentences[0]['t1']}s/{repeated_sentences[0]['t2']}s)")
        if false_starts:
            parts.append(f"false_start_count={len(false_starts)} ('{false_starts[0]['phrase']}' @ {false_starts[0]['t1']}s)")
        if dup_ngrams:
            parts.append(f"duplicate_4gram_count={len(dup_ngrams)} ('{dup_ngrams[0]['ngram']}' @ {dup_ngrams[0]['t1']}s/{dup_ngrams[0]['t2']}s)")
        res.fail("VO_CLEAN", "VO RETAKE/DUPLICATE VIOLATION in re-transcribed vo_master: " + " | ".join(parts))
    else:
        res.ok(
            "VO_CLEAN",
            f"Post-assembly VO re-transcription passed ({len(words)} words): repeated_sentence_count=0, false_start_count=0, duplicate_4gram_count=0.",
        )


# ---------------------------------------------------------------------------
# CHECK 11: AUDIO SEAM / CLICK & DISCONTINUITY CHECK
# ---------------------------------------------------------------------------
def check_audio_seams(
    audio_path: Path | None,
    plan: dict[str, Any],
    explicit_cuts: list[float] | None,
    res: ValidationResult,
) -> None:
    if audio_path is None or not audio_path.is_file() or not shutil.which("ffmpeg"):
        return
    try:
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(audio_path),
            "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "pipe:1",
        ])
    except Exception as exc:
        res.warn("AUDIO_SEAMS", f"Could not decode audio for seam check: {exc}")
        return

    sr = 48000
    n_samples = len(raw) // 4
    if n_samples < sr:
        return

    # Use numpy if available for fast vectorized inspection
    try:
        import numpy as np
        x = np.frombuffer(raw, dtype=np.float32)
    except Exception:
        res.warn("AUDIO_SEAMS", "NumPy unavailable; skipping sample-level audio seam inspection.")
        return

    total_sec = len(x) / sr
    cuts: list[float] = []
    if explicit_cuts:
        cuts = [c for c in explicit_cuts if 0.15 < c < total_sec - 0.15]
        mode_lbl = "explicit_cut_boundaries"
    else:
        # Derive cut boundaries from plan if within this file's duration (+/- 2s)
        t_acc = 0.0
        for s in extract_timeline_items(plan):
            d = float(s.get("dur_sec") or 0.0)
            ts = float(s.get("tl_start", t_acc))
            if 0.15 < ts < total_sec - 0.15:
                cuts.append(ts)
            t_acc = ts + d
        # Fallback: sample every 1s window boundary if plan doesn't match clip duration
        if not cuts or (t_acc > 0 and abs(t_acc - total_sec) > 5.0):
            cuts = [float(sec) for sec in range(1, int(total_sec))]
            mode_lbl = "rolling_1s_grid"
        else:
            mode_lbl = "plan_cut_boundaries"

    click_hits: list[dict[str, Any]] = []
    jump_hits: list[dict[str, Any]] = []
    win_click = int(0.025 * sr)   # +/-25ms around cut
    win_rms = int(0.080 * sr)     # 80ms pre vs 80ms post

    for c_sec in cuts:
        ci = int(round(c_sec * sr))
        if ci - win_rms < 0 or ci + win_rms >= len(x):
            continue
        seg = x[ci - win_click : ci + win_click]
        max_diff = float(np.max(np.abs(np.diff(seg)))) if len(seg) > 1 else 0.0
        if max_diff > 0.42:
            click_hits.append({"t_sec": round(c_sec, 3), "max_sample_step": round(max_diff, 3)})

        pre_rms = float(np.sqrt(np.mean(x[ci - win_rms : ci] ** 2) + 1e-12))
        post_rms = float(np.sqrt(np.mean(x[ci : ci + win_rms] ** 2) + 1e-12))
        pre_db = 20.0 * (np.log10(max(pre_rms, 1e-6)))
        post_db = 20.0 * (np.log10(max(post_rms, 1e-6)))
        # Detect abrupt quiet-floor dropouts / harsh room-tone jumps right across a cut
        if abs(post_db - pre_db) > 22.0 and min(pre_db, post_db) < -38.0:
            jump_hits.append({
                "t_sec": round(c_sec, 3),
                "pre_db": round(pre_db, 1),
                "post_db": round(post_db, 1),
                "delta_db": round(abs(post_db - pre_db), 1),
            })

    res.audit["audio_seams"] = {
        "mode": mode_lbl,
        "boundaries_checked": len(cuts),
        "click_count": len(click_hits),
        "floor_jump_count": len(jump_hits),
        "clicks_sample": click_hits[:8],
        "floor_jumps_sample": jump_hits[:8],
        "passed": len(click_hits) == 0 and len(jump_hits) == 0,
    }

    if click_hits or jump_hits:
        msgs = []
        if click_hits:
            msgs.append(f"{len(click_hits)} sample click(s) (worst @ {click_hits[0]['t_sec']}s step={click_hits[0]['max_sample_step']})")
        if jump_hits:
            msgs.append(f"{len(jump_hits)} abrupt floor jump(s) (e.g. @ {jump_hits[0]['t_sec']}s Δ={jump_hits[0]['delta_db']} dB)")
        res.fail(
            "AUDIO_SEAMS",
            "AUDIO SEAM/DISCONTINUITY FAILURE: " + " | ".join(msgs)
            + ". Use continuous scene ambience beds + 300ms-750ms constant-power crossfades.",
        )
    else:
        res.ok(
            "AUDIO_SEAMS",
            f"Smooth audio seams verified across {len(cuts)} boundaries ({mode_lbl}): 0 clicks, 0 abrupt noise-floor jumps.",
        )


# ---------------------------------------------------------------------------
# CHECK 12: CANONICAL COLOR PIPELINE & ANTI-ZOOMPAN COMPOSITOR CHECK
# ---------------------------------------------------------------------------
def check_color_and_compositor(render_script: Path | None, res: ValidationResult) -> None:
    color_dir = ROOT / "assets" / "color"
    req_py = color_dir / "film_print_grade.py"
    req_lut = color_dir / "warm_negative_film.cube"
    req_node_tree = color_dir / "warm_film_node_tree.md"

    missing_color = [p.name for p in (req_py, req_lut, req_node_tree) if not p.is_file()]
    cubes = sorted(p.name for p in color_dir.glob("*.cube") if p.is_file()) if color_dir.is_dir() else []

    if missing_color:
        res.fail(
            "COLOR_ASSET",
            f"Missing canonical color asset(s) in assets/color/: {', '.join(missing_color)}.",
        )
    else:
        res.ok(
            "COLOR_ASSET",
            f"Canonical color pipeline verified in assets/color/: film_print_grade.py + {', '.join(cubes)} + warm_film_node_tree.md",
        )

    pipeline_invoked = None
    zoompan_found = False
    if render_script and render_script.is_file():
        src = render_script.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"\bzoompan\s*=", src):
            zoompan_found = True
            res.fail(
                "COMPOSITOR",
                f"BANNED CRUDE FFMPEG ZOOMPAN detected in {render_script.name}. "
                f"Route all editorial photo/document/map sequences through .agents/skills/layered-motion-engine (Playwright/Chromium, Remotion, or WebGL compositor).",
            )
        else:
            res.ok("COMPOSITOR", f"No banned FFmpeg zoompan detected in {render_script.name}.")

        # Verify Editorial Motion Stack docs/skill & Natural Earth global maps exist in workspace
        editorial_skill = ROOT / ".agents" / "skills" / "layered-motion-engine" / "SKILL.md"
        editorial_matrix = ROOT / "docs" / "motion_capability_matrix.md"
        maps_geojson = ROOT / "assets" / "maps" / "ne_110m_countries.geojson"
        if editorial_skill.is_file() and editorial_matrix.is_file():
            res.ok("MOTION_STACK", "Editorial Motion Stack skill & capability matrix verified.")
        else:
            res.warn("MOTION_STACK", "Missing .agents/skills/layered-motion-engine/SKILL.md or docs/motion_capability_matrix.md.")
        if maps_geojson.is_file():
            res.ok("MOTION_STACK", "Offline Natural Earth global vector cartography verified (assets/maps/).")

        # Block TikTok/Reels slop tokens in render scripts (Conflict Filter)
        slop_tokens = re.findall(r"\b(karaoke_captions|loud_gaming_pop|emoji_burst|tiktok_pop|punch_zoom_spam)\b", src, flags=re.IGNORECASE)
        if slop_tokens:
            res.fail(
                "CONFLICT_FILTER",
                f"BANNED TIKTOK/REELS SLOP token(s) in {render_script.name}: {', '.join(sorted(set(slop_tokens)))}.",
            )

        # Block retired reference_matched.cube or custom LUT generation in render scripts
        if re.search(r"reference_matched\.cube|generate_reference_matched_cube", src, flags=re.IGNORECASE):
            res.fail(
                "COLOR_PIPELINE",
                f"RETIRED LUT VIOLATION in {render_script.name}: references deprecated 'reference_matched.cube' or LUT generation. "
                f"Use canonical assets/color/film_print_grade.py (build_film_print_grade) + assets/color/warm_negative_film.cube ONLY.",
            )

        uses_grade_py = bool(re.search(r"\b(build_film_print_grade|film_print_grade)\b", src))
        uses_user_lut = bool(re.search(r"warm_negative_film\.cube|print_film_emulation\.cube", src))
        pipeline_invoked = uses_grade_py and uses_user_lut
        if not pipeline_invoked:
            res.fail(
                "COLOR_PIPELINE",
                f"Render script {render_script.name} MUST directly invoke the canonical color grading pipeline "
                f"(assets/color/film_print_grade.py -> build_film_print_grade + assets/color/warm_negative_film.cube). "
                f"Found film_print_grade={uses_grade_py}, lut_ref={uses_user_lut}. Do NOT guess filters or bypass film_print_grade.py.",
            )
        else:
            res.ok(
                "COLOR_PIPELINE",
                f"Render script {render_script.name} directly invokes canonical color pipeline (film_print_grade.py + .cube LUT).",
            )

    res.audit["color_pipeline"] = {
        "assets_dir": str(color_dir),
        "missing_assets": missing_color,
        "cubes": cubes,
        "render_script": str(render_script) if render_script else None,
        "canonical_pipeline_invoked": pipeline_invoked,
        "zoompan_found": zoompan_found,
        "passed": (not missing_color) and (not zoompan_found) and (pipeline_invoked is not False),
    }


# ---------------------------------------------------------------------------
# 13-15. LAYERED MOTION CRAFT, SCORE VARIETY & TACTILE SFX (Rules 4 & 7)
# ---------------------------------------------------------------------------
LEGACY_CRAFT_FILMS = 0  # raise this if you bring in films cut before the layered engine
BRIDGE_TYPES = {"open", "drop", "hit", "swell", "ambient", "overlap"}


def craft_is_strict(film_dir: Path | None, plan: dict[str, Any], mode: str) -> bool:
    """Films numbered up to LEGACY_CRAFT_FILMS only warn, unless their plan says craft_version 2. Everything else blocks."""
    if mode != "auto":
        return mode == "strict"
    if int(plan.get("craft_version", 0) or 0) >= 2:
        return True
    m = re.match(r"^film_(\d+)", film_dir.name) if film_dir else None
    return not (m and int(m.group(1)) <= LEGACY_CRAFT_FILMS)


def _report(res: ValidationResult, check: str, problems: list[str], strict: bool, good: str) -> None:
    if not problems:
        res.ok(check, good)
        return
    text = "; ".join(problems[:8]) + (f"; and {len(problems) - 8} more" if len(problems) > 8 else "")
    if strict:
        res.fail(check, text)
    else:
        res.warn(check, "Cut before the layered engine, so this does not block. " + text)


def _motion_manifest(item: dict[str, Any], film_dir: Path | None) -> tuple[Path | None, dict[str, Any] | None]:
    src = Path(str(item.get("source") or item.get("clip") or ""))
    video = src if src.is_absolute() else (film_dir / src if film_dir else src)
    side = video.with_suffix(".motion.json")
    if not side.is_file():
        return video, None
    try:
        return video, json.loads(side.read_text(encoding="utf-8"))
    except ValueError:
        return video, {}


def check_motion_craft(plan: dict[str, Any], film_dir: Path | None, strict: bool, res: ValidationResult) -> None:
    """Reads the .motion.json the renderer measured from each built scene. It proves depth, cadence and
    camera life; it cannot judge whether the picture is any good. That is the contact-sheet review."""
    bad: list[str] = []
    looks: set[str] = set()
    items = [i for i in extract_timeline_items(plan) if is_editorial_motion_item(i)]
    for it in items:
        name = str(it.get("id") or it.get("source"))
        video, m = _motion_manifest(it, film_dir)
        if m is None:
            bad.append(f"{name}: no .motion.json beside its video (render with layered-motion-engine/engine/render_layered.py)")
            continue
        need = 2 if m.get("overlay") else 4
        if len(m.get("layer_roles", [])) < need or len(m.get("z_depths", [])) < (2 if m.get("overlay") else 3):
            bad.append(f"{name}: flat, {len(m.get('layer_roles', []))} layer jobs at {len(m.get('z_depths', []))} depths")
        fps = float(m.get("fps", 24) or 24)
        if abs(float(m.get("pose_fps", 0) or 0) - (15 if fps == 30 else 12)) > 0.01:
            bad.append(f"{name}: graphics step at {m.get('pose_fps')} fps, not on twos ({15 if fps == 30 else 12})")
        if m.get("graphic_motion_blur") is not False:
            bad.append(f"{name}: motion blur is on for graphics")
        if m.get("camera_still_samples", 1):
            bad.append(f"{name}: camera stops moving")
        if m.get("simultaneous_entrances_max", 99) > 2:
            bad.append(f"{name}: {m.get('simultaneous_entrances_max')} elements enter on the same frame")
        if any(not t.get("why") for t in m.get("tracking_transitions", [])):
            bad.append(f"{name}: tracking transition without a reason")
        if video and video.is_file() and m.get("sha256") and hashlib.sha256(video.read_bytes()).hexdigest() != m["sha256"]:
            bad.append(f"{name}: video changed after its .motion.json was written")
        looks.add(str(m.get("look")))
    if film_dir and (film_dir / "project" / "scripts").is_dir():
        for f in sorted((film_dir / "project" / "scripts").glob("*.py")):
            if re.search(r"\bzoompan\s*=", f.read_text(encoding="utf-8", errors="ignore")):
                bad.append(f"{f.name}: uses the banned FFmpeg zoompan")
    res.audit["motion_craft"] = {"strict": strict, "graphics": len(items), "looks": sorted(looks), "problems": bad}
    if not items and not bad:
        res.ok("MOTION_CRAFT", "No motion graphics in this plan to check here.")
        return
    _report(res, "MOTION_CRAFT", bad, strict, f"{len(items)} graphics have real depth, step on twos without blur, and never let the camera stop.")


def _plan_duration(plan: dict[str, Any]) -> float:
    ends = [float(i.get("tl_end") or 0) for i in extract_timeline_items(plan)]
    return float(plan.get("total_duration_sec") or 0) or max(ends, default=0.0)


def check_music_variety(plan: dict[str, Any], film_dir: Path | None, stem: Path | None, sheet_path: Path | None, strict: bool, res: ValidationResult) -> None:
    """Cue sheet = intent, stem = proof. Limits sit well inside what the reference films measure
    (documentary-production/references/dynamic_music_architecture.md)."""
    dur = _plan_duration(plan)
    full = dur >= 180
    bad: list[str] = []
    audit: dict[str, Any] = {"strict": strict}
    if sheet_path is None or not sheet_path.is_file():
        bad.append("no cue sheet (project/timelines/music_cues.json)")
    else:
        sheet = json.loads(sheet_path.read_text(encoding="utf-8"))
        cues = sheet.get("cues", [])
        moods = {c.get("mood") for c in cues}
        audit.update(cues=len(cues), moods=sorted(str(m) for m in moods))
        if len(cues) < (4 if full else 2):
            bad.append(f"only {len(cues)} cue(s) for {dur:.0f}s")
        if len(moods) < (3 if full else 2):
            bad.append(f"only {len(moods)} mood(s)")
        for i, c in enumerate(cues):
            b = (c.get("bridge_in") or {}).get("type")
            if b not in BRIDGE_TYPES or (b == "open" and i):
                bad.append(f"cue {c.get('id', i)}: no written bridge into it")
            if c.get("mood") != "silence" and c.get("instrumental") is not True:
                bad.append(f"cue {c.get('id', i)}: not confirmed instrumental")
    if stem is None or not stem.is_file():
        bad.append("no music stem to measure (audio/stems/music.wav)")
    else:
        try:
            sys.path.insert(0, str(ROOT / "tools"))
            import music_analysis as ma

            r = ma.analyze(ma.decode(stem))
        except Exception as exc:  # unreadable audio must never pass as varied music
            bad.append(f"could not measure {stem.name}: {exc}")
        else:
            audit["measured"] = {k: v for k, v in r.items() if k != "changes"}
            if "error" in r:
                bad.append(f"stem is {r['error']}")
            else:
                if dur and abs(r["duration_sec"] - dur) > 5:
                    bad.append(f"stem lasts {r['duration_sec']:.0f}s but the film lasts {dur:.0f}s")
                if r["distinct_movements"] < (3 if full else 2):
                    bad.append(f"FLAT SCORE: only {r['distinct_movements']} distinct movement(s) heard")
                if r["longest_section_sec"] > 150:
                    bad.append(f"music runs {r['longest_section_sec']:.0f}s without a change (limit 150)")
                if r["contour_range_db"] < 6:
                    bad.append(f"level barely moves ({r['contour_range_db']} dB, need 6)")
                if full and len(r["drop_pockets"]) < max(2, int(dur // 180)):
                    bad.append(f"only {len(r['drop_pockets'])} drop(s) to silence (need {max(2, int(dur // 180))})")
    res.audit["music_variety"] = {**audit, "problems": bad}
    m = audit.get("measured", {})
    _report(res, "MUSIC_VARIETY", bad, strict, f"{audit.get('cues')} cues, {m.get('distinct_movements')} distinct movements, {len(m.get('drop_pockets', []))} drops, {m.get('contour_range_db')} dB of movement.")


def check_micro_sfx(plan: dict[str, Any], film_dir: Path | None, stem: Path | None, strict: bool, res: ValidationResult) -> None:
    """Every graphic event and marked transition needs an effect within one frame, and it must be audible in the stem."""
    bad: list[str] = []
    events: list[dict[str, Any]] = []
    side = stem.with_name("sfx_events.json") if stem else None
    if stem is None or not stem.is_file() or side is None or not side.is_file():
        bad.append("no effects layer (audio/stems/sfx.wav + sfx_events.json from tools/build_score.py)")
    else:
        events = json.loads(side.read_text(encoding="utf-8"))
        times = sorted(float(e["t"]) for e in events)
        near = lambda t, w: any(abs(t - x) <= w for x in times)
        frame = 1.0 / float(plan.get("fps") or 24) + 0.002
        for it in extract_timeline_items(plan):
            t0, d = float(it.get("tl_start") or 0), item_duration_sec(it)
            name = str(it.get("id") or it.get("source"))
            if is_editorial_motion_item(it):
                _, m = _motion_manifest(it, film_dir)
                want = [t0 + float(e["t"]) - float(it.get("in_sec") or 0) for e in (m or {}).get("sfx_events", [])]
                want = [t for t in want if t0 <= t < t0 + d]
                missed = [t for t in want if not near(t, frame)]
                if missed:
                    bad.append(f"{name}: {len(missed)} of {len(want)} movements are silent (first at {missed[0]:.2f}s)")
                elif not want and not any(t0 - 0.1 <= x < t0 + d for x in times):
                    bad.append(f"{name}: graphic has no effects at all")
            if it.get("transition") and str(it["transition"]).lower() not in ("cut", "none") and not near(t0, 0.5):
                bad.append(f"{name}: '{it['transition']}' transition has no sound")
        try:
            import numpy as np

            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(stem), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
            x = np.frombuffer(raw, np.float32)
            quiet = [t for t in times if (w := x[max(0, int((t - 0.05) * 8000)):int((t + 0.5) * 8000)]).size == 0 or np.abs(w).max() < 10 ** (-55 / 20)]
        except Exception as exc:
            bad.append(f"could not read {stem.name}: {exc}")
        else:
            if quiet:
                bad.append(f"{len(quiet)} listed effect(s) cannot be heard in the stem (first at {quiet[0]:.2f}s)")
        if not events:
            bad.append("effects list is empty")
    res.audit["micro_sfx"] = {"strict": strict, "events": len(events), "problems": bad}
    _report(res, "MICRO_SFX", bad, strict, f"{len(events)} effects, audible and within one frame of the movement they belong to.")


# ---------------------------------------------------------------------------
# AUTO-DISCOVERY FOR --film-dir
# ---------------------------------------------------------------------------
def auto_discover_paths(
    film_dir: Path | None,
    plan: Path | None,
    raw_dir: Path | None,
    manifest: Path | None,
    script: Path | None,
    subtitles: Path | None,
    audio: Path | None,
    fonts_dir: Path | None,
    audit_out: Path | None,
) -> dict[str, Path | None]:
    if film_dir is None:
        return {
            "plan": plan,
            "raw_dir": raw_dir,
            "manifest": manifest,
            "script": script,
            "subtitles": subtitles,
            "audio": audio,
            "fonts_dir": fonts_dir,
            "audit_out": audit_out,
        }

    if raw_dir is None and (film_dir / "raw_clips").is_dir():
        raw_dir = film_dir / "raw_clips"
    if fonts_dir is None and (film_dir / "project" / "fonts").is_dir():
        fonts_dir = film_dir / "project" / "fonts"
    if manifest is None:
        cand = film_dir / "project" / "timelines" / "footage_manifest.json"
        if cand.is_file():
            manifest = cand
    if plan is None:
        for name in ("final_edit_plan.json", "edit_plan.json", "cinema_edit_plan.json"):
            cand = film_dir / "project" / "timelines" / name
            if cand.is_file():
                plan = cand
                break
    if script is None:
        for name in ("narration_script.md", "script.md", "vo_script.md"):
            cand = film_dir / "scripts" / name
            if cand.is_file():
                script = cand
                break
    if subtitles is None:
        sub_dir = film_dir / "subtitles"
        if sub_dir.is_dir():
            ass_files = sorted(sub_dir.glob("*.ass"))
            srt_files = sorted(sub_dir.glob("*.srt"))
            if ass_files:
                subtitles = ass_files[-1]
            elif srt_files:
                subtitles = srt_files[-1]
    if audit_out is None:
        audit_out = film_dir / "project" / "timelines" / "clip_usage_audit.json"

    return {
        "plan": plan,
        "raw_dir": raw_dir,
        "manifest": manifest,
        "script": script,
        "subtitles": subtitles,
        "audio": audio,
        "fonts_dir": fonts_dir,
        "audit_out": audit_out,
    }


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="validate_film_build.py",
        description="Mandatory pre-render & master validation gate for cinematic editorial films.",
    )
    p.add_argument("--film-dir", type=Path, default=None, help="Path to isolated film_XX directory.")
    p.add_argument("--plan", type=Path, default=None, help="Path to edit_plan.json / final_edit_plan.json.")
    p.add_argument("--raw-dir", type=Path, default=None, help="Path to film_XX/raw_clips directory.")
    p.add_argument("--manifest", type=Path, default=None, help="Optional footage_manifest.json (for usable/rejected flags).")
    p.add_argument("--script", type=Path, default=None, help="Path to locked approved narration_script.md.")
    p.add_argument("--subtitles", type=Path, default=None, help="Path to locked .ass or .srt subtitle file.")
    p.add_argument("--audio", type=Path, default=None, help="Path to mixed master audio (.wav) or rendered master (.mp4) for LUFS/dBTP check.")
    p.add_argument("--fonts-dir", type=Path, default=None, help="Path to project fonts directory (fallback checks assets/fonts/).")
    p.add_argument("--render-script", type=Path, default=None, help="Optional render script path to verify explicit fontsdir & zero fallbacks.")
    p.add_argument("--audit-out", type=Path, default=None, help="Output path for clip_usage_audit.json.")
    p.add_argument("--vo-master", type=Path, default=None, help="Path to standalone cleaned vo_master.wav.")
    p.add_argument("--vo-transcript", type=Path, default=None, help="Path to post-cleanup re-transcription JSON of vo_master.wav.")
    p.add_argument("--cut-times", type=str, default=None, help="Optional comma-separated cut boundary timestamps (seconds) for audio seam check.")
    p.add_argument("--require-blueprint", action="store_true", help="Hard-fail if scripts/cinema_grammar_blueprint.md is missing.")
    p.add_argument("--require-audio", action="store_true", help="Hard-fail if no --audio master file is supplied for loudness verification.")
    p.add_argument("--require-previews", action="store_true", help="Hard-fail if fewer than 2 preview frames exist in exports/ or project/qc/.")
    p.add_argument("--music-stem", type=Path, default=None, help="Unducked music stem (default: film_XX/audio/stems/music.wav).")
    p.add_argument("--sfx-stem", type=Path, default=None, help="Effects stem with sfx_events.json beside it (default: film_XX/audio/stems/sfx.wav).")
    p.add_argument("--music-cues", type=Path, default=None, help="Cue sheet (default: film_XX/project/timelines/music_cues.json).")
    p.add_argument("--craft", choices=("auto", "strict", "legacy"), default="auto", help="Checks 13-15: auto blocks new films and only warns on film_01-03 unless their plan sets craft_version 2.")
    p.add_argument("--json-report", type=Path, default=None, help="Optional path to save full JSON validation report.")
    return p


def main() -> int:
    args = build_arg_parser().parse_args()
    film_dir = args.film_dir.resolve() if args.film_dir else None

    resolved = auto_discover_paths(
        film_dir=film_dir,
        plan=args.plan.resolve() if args.plan else None,
        raw_dir=args.raw_dir.resolve() if args.raw_dir else None,
        manifest=args.manifest.resolve() if args.manifest else None,
        script=args.script.resolve() if args.script else None,
        subtitles=args.subtitles.resolve() if args.subtitles else None,
        audio=args.audio.resolve() if args.audio else None,
        fonts_dir=args.fonts_dir.resolve() if args.fonts_dir else None,
        audit_out=args.audit_out.resolve() if args.audit_out else None,
    )

    res = ValidationResult()

    # 1. Scaffolding & Phase 0 Blueprint
    check_scaffolding_and_blueprint(film_dir, args.require_blueprint, res)

    # Load edit plan
    plan_data: dict[str, Any] = {}
    plan_path = resolved["plan"]
    if plan_path is None:
        res.fail("PLAN", "No edit plan JSON found or provided (pass --plan <path> or --film-dir <film_XX>).")
    elif not plan_path.is_file():
        res.fail("PLAN", f"Edit plan JSON does not exist: {plan_path}")
    else:
        try:
            plan_data = json.loads(plan_path.read_text(encoding="utf-8"))
            res.ok("PLAN", f"Loaded edit plan: {plan_path}")
        except Exception as exc:
            res.fail("PLAN", f"Invalid JSON in {plan_path}: {exc}")

    # 2. Zero Clip Recycling & Ruthless Curation (Best Shots Only)
    if plan_data:
        check_clip_usage_and_recycling(
            plan=plan_data,
            raw_dir=resolved["raw_dir"],
            manifest_path=resolved["manifest"],
            audit_out=resolved["audit_out"],
            res=res,
        )
        # 3. All-Out Editorial Motion Density, Anti-Slop & Dynamic Pacing Contrast
        check_editorial_craft(plan_data, res)

    # 4. Verified cinema Serif Font & Subtitle Styling
    cues = check_fonts_and_subtitles(
        plan=plan_data,
        film_dir=film_dir,
        fonts_dir=resolved["fonts_dir"],
        sub_path=resolved["subtitles"],
        render_script=args.render_script.resolve() if args.render_script else None,
        res=res,
    )

    # 5. Strict Caption Lock (Exact Word-Diff Check)
    check_caption_lock(resolved["script"], cues, res)

    # 6. Broadcast Audio Loudness (-14 LUFS +/- 1.0, <= -1.0 dBTP)
    check_audio_loudness(resolved["audio"], plan_data, args.require_audio, res)

    # 7. Preview Still Frames Gate
    check_preview_frames(film_dir, args.require_previews, res)

    # 8. Documentary Breathing Ratio & 3-Mode Architecture
    if plan_data:
        check_documentary_breathing(plan_data, cues, res)
        # 9. Strict Location & Visual Context Alignment
        check_location_alignment(plan_data, res)

    # 10. Post-Assembly VO Re-Transcription & Duplicate-Take Detector
    vo_master = args.vo_master.resolve() if args.vo_master else None
    vo_transcript = args.vo_transcript.resolve() if args.vo_transcript else None
    if film_dir is not None:
        if vo_master is None and (film_dir / "audio" / "vo_master.wav").is_file():
            vo_master = (film_dir / "audio" / "vo_master.wav").resolve()
        if vo_transcript is None and (film_dir / "project" / "timelines" / "vo_master_transcript.json").is_file():
            vo_transcript = (film_dir / "project" / "timelines" / "vo_master_transcript.json").resolve()
    check_vo_duplicate_takes(
        vo_master=vo_master,
        vo_transcript=vo_transcript,
        script_path=resolved["script"],
        film_dir=film_dir,
        res=res,
    )

    # 11. Audio Seam / Click & Discontinuity Check
    explicit_cuts = None
    if args.cut_times:
        try:
            explicit_cuts = [float(x.strip()) for x in args.cut_times.split(",") if x.strip()]
        except ValueError:
            res.warn("AUDIO_SEAMS", f"Could not parse --cut-times='{args.cut_times}'.")
    check_audio_seams(resolved["audio"], plan_data, explicit_cuts, res)

    # 12. Reference Color Asset & Anti-Zoompan Compositor Check
    check_color_and_compositor(args.render_script.resolve() if args.render_script else None, res)

    # 13-15. Layered motion craft, score variety, tactile effects
    if plan_data:
        strict = craft_is_strict(film_dir, plan_data, args.craft)
        pick = lambda given, *parts: given.resolve() if given else (film_dir.joinpath(*parts) if film_dir else None)
        check_motion_craft(plan_data, film_dir, strict, res)
        check_music_variety(plan_data, film_dir, pick(args.music_stem, "audio", "stems", "music.wav"), pick(args.music_cues, "project", "timelines", "music_cues.json"), strict, res)
        check_micro_sfx(plan_data, film_dir, pick(args.sfx_stem, "audio", "stems", "sfx.wav"), strict, res)

    # Print structured report
    print("=" * 68)
    print("  CINEMATIC EDITORIAL FILM — PRE-RENDER VALIDATION GATE")
    print("=" * 68)
    for line in res.info:
        print(f"  [PASS] {line}")
    for line in res.warnings:
        print(f"  [WARN] {line}")
    for line in res.errors:
        print(f"  [FAIL] {line}", file=sys.stderr)
    print("-" * 68)

    if args.json_report:
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(
            json.dumps(
                {
                    "passed": res.passed,
                    "errors": res.errors,
                    "warnings": res.warnings,
                    "info": res.info,
                    "audit": res.audit,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    if res.passed:
        print("  RESULT: PASSED — Build cleared for rendering.")
        print("=" * 68)
        return 0

    print(
        f"  RESULT: BLOCKED — {len(res.errors)} violation(s) MUST be fixed before rendering.",
        file=sys.stderr,
    )
    print("=" * 68, file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
