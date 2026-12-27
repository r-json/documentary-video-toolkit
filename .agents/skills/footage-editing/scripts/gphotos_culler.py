#!/usr/bin/env python3
"""
gphotos_culler.py — Storage-Safe & Credit-Saving Google Photos Smart Culler.

Mode A (Scan, Pre-filter & Build Contact Sheets — ZERO full-res downloads):
  python .agents/skills/footage-editing/scripts/gphotos_culler.py \
    --scan "https://photos.app.goo.gl/..."

Mode B (Download ONLY Selected Winners with Disk Space Safety Guard):
  python .agents/skills/footage-editing/scripts/gphotos_culler.py \
    --download-selected ./work/selected_ids.json \
    --output ./raw_clips \
    --min-free-gb 3.0
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import cv2
import imagehash
import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

# Sheet geometry: 6 cols x 5 rows = 30 tiles per sheet, exact 1920x1600px JPEG
SHEET_COLS = 6
SHEET_ROWS = 5
TILES_PER_SHEET = SHEET_COLS * SHEET_ROWS
TILE_W = 320
TILE_H = 320
SHEET_W = SHEET_COLS * TILE_W   # 1920
SHEET_H = SHEET_ROWS * TILE_H   # 1600
LABEL_BAR_H = 28

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://photos.google.com/",
}

DURATION_RE = re.compile(r"\b(?:(\d{1,2}):)?(\d{1,2}):(\d{2})\b")


def strip_lh3_size_suffix(url: str) -> str:
    """Return base lh3.googleusercontent.com URL without trailing =w...-h... params."""
    if not url:
        return ""
    if "googleusercontent.com" not in url:
        return url
    # Keep everything before the last '=' parameter block in the path
    parts = url.split("=")
    if len(parts) > 1 and re.match(r"^[whsdcpnovrmk0-9-]+$", parts[-1].split("?")[0], re.I):
        return "=".join(parts[:-1])
    return url.split("?")[0]


def get_free_gb(path: Path) -> float:
    check_path = path if path.exists() else path.parent
    while not check_path.exists() and check_path != check_path.parent:
        check_path = check_path.parent
    usage = shutil.disk_usage(check_path)
    return usage.free / (1024 ** 3)


def dir_size_mb(path: Path) -> float:
    if not path.exists():
        return 0.0
    total = 0
    for p in path.rglob("*"):
        if p.is_file():
            try:
                total += p.stat().st_size
            except OSError:
                pass
    return total / (1024 ** 2)


def load_label_font(size: int = 16) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/julietaula-montserrat-fonts/Montserrat-Bold.otf",
        "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# MODE A: Playwright Scan (Virtualized DOM safe)
# ---------------------------------------------------------------------------

HARVEST_JS = r"""
() => {
  const results = [];
  const anchors = document.querySelectorAll('a[href*="/photo/"]');
  for (const a of anchors) {
    const href = a.href || a.getAttribute('href') || '';
    if (!href || !href.includes('/photo/')) continue;

    const aria = a.getAttribute('aria-label') || '';

    // Locate lh3.googleusercontent.com thumbnail from <img> or background-image
    let thumbUrl = '';
    const img = a.querySelector('img[src*="googleusercontent.com"]');
    if (img && img.src) {
      thumbUrl = img.src;
    } else {
      // Check data-src or style background-image on anchor and descendants
      const els = [a, ...a.querySelectorAll('div, span, img')];
      for (const el of els) {
        const bg = el.style?.backgroundImage || getComputedStyle(el).backgroundImage || '';
        if (bg && bg.includes('googleusercontent.com')) {
          const m = bg.match(/url\(["']?(https?:\/\/[^"')]+)["']?\)/);
          if (m) { thumbUrl = m[1]; break; }
        }
        const ds = el.getAttribute && (el.getAttribute('data-src') || el.getAttribute('src') || '');
        if (ds && ds.includes('googleusercontent.com')) {
          thumbUrl = ds; break;
        }
      }
    }

    // Detect media type and video duration badge
    const textContent = (a.innerText || a.textContent || '').trim();
    const durMatch = textContent.match(/\b(?:\d{1,2}:)?\d{1,2}:\d{2}\b/);
    const hasVideoAria = /\bvideo\b/i.test(aria);
    const hasPlaySvg = !!a.querySelector('svg path[d*="M8 5v14l11-7"], [aria-label*="Video" i], [aria-label*="Play" i]');
    const isVideo = Boolean(hasVideoAria || durMatch || hasPlaySvg);
    const durationStr = durMatch ? durMatch[0] : '';

    // Extract date/time hint if present in aria-label
    results.push({
      item_url: href.split('?')[0],
      thumb_raw: thumbUrl,
      media_type: isVideo ? 'VID' : 'IMG',
      duration: durationStr,
      aria_label: aria
    });
  }
  return results;
}
"""

FIND_SCROLL_CONTAINER_JS = r"""
() => {
  // Google Photos often scrolls an inner container instead of window
  const candidates = [];
  const all = document.querySelectorAll('div, main, c-wiz');
  for (const el of all) {
    const st = getComputedStyle(el);
    const overflowY = st.overflowY;
    if ((overflowY === 'auto' || overflowY === 'scroll') && el.scrollHeight > el.clientHeight + 200) {
      candidates.push({
        el,
        score: el.scrollHeight * (el.clientWidth / Math.max(window.innerWidth, 1))
      });
    }
  }
  candidates.sort((a, b) => b.score - a.score);
  if (candidates.length > 0) {
    const target = candidates[0].el;
    target.setAttribute('data-gphotos-scroll-target', '1');
    return {
      found: true,
      scrollHeight: target.scrollHeight,
      clientHeight: target.clientHeight,
      scrollTop: target.scrollTop
    };
  }
  return {
    found: false,
    scrollHeight: document.documentElement.scrollHeight,
    clientHeight: window.innerHeight,
    scrollTop: window.scrollY
  };
}
"""

SCROLL_STEP_JS = r"""
(stepPx) => {
  const el = document.querySelector('[data-gphotos-scroll-target="1"]');
  if (el && el.scrollHeight > el.clientHeight + 50) {
    const before = el.scrollTop;
    el.scrollTop = Math.min(el.scrollHeight, el.scrollTop + stepPx);
    return {
      mode: 'container',
      before,
      after: el.scrollTop,
      scrollHeight: el.scrollHeight,
      clientHeight: el.clientHeight
    };
  }
  const before = window.scrollY;
  window.scrollBy(0, stepPx);
  return {
    mode: 'window',
    before,
    after: window.scrollY,
    scrollHeight: document.documentElement.scrollHeight,
    clientHeight: window.innerHeight
  };
}
"""


def scan_album_playwright(album_url: str, max_stale_steps: int = 12) -> tuple[str, list[dict[str, Any]]]:
    from playwright.sync_api import sync_playwright

    harvested: dict[str, dict[str, Any]] = {}
    album_title = ""

    print(f"[scan] Launching headless Chromium for: {album_url}", flush=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled", "--no-sandbox"],
        )
        context = browser.new_context(
            viewport={"width": 1440, "height": 960},
            user_agent=DEFAULT_HEADERS["User-Agent"],
        )
        page = context.new_page()
        page.goto(album_url, wait_until="domcontentloaded", timeout=60000)

        # Wait for initial grid items to appear
        try:
            page.wait_for_selector('a[href*="/photo/"]', timeout=30000)
        except Exception:
            print("[scan] Warning: timed out waiting for photo anchors; trying one reload...", flush=True)
            page.wait_for_timeout(4000)

        page.wait_for_timeout(2000)
        album_title = page.title() or ""
        sc_info = page.evaluate(FIND_SCROLL_CONTAINER_JS)
        print(
            f"[scan] Album loaded: '{album_title}' | scroll_mode={'container' if sc_info['found'] else 'window'} "
            f"(height={sc_info['scrollHeight']})",
            flush=True,
        )

        # Always harvest top first
        def harvest_now() -> int:
            batch = page.evaluate(HARVEST_JS)
            added = 0
            for item in batch:
                key = item["item_url"]
                if not key:
                    continue
                base = strip_lh3_size_suffix(item.get("thumb_raw", ""))
                existing = harvested.get(key)
                if existing is None:
                    harvested[key] = {
                        "item_url": key,
                        "base_url": base,
                        "media_type": item["media_type"],
                        "duration": item["duration"],
                        "aria_label": item["aria_label"],
                    }
                    added += 1
                else:
                    # Enrich missing fields from later DOM mounts
                    if not existing["base_url"] and base:
                        existing["base_url"] = base
                    if existing["media_type"] != "VID" and item["media_type"] == "VID":
                        existing["media_type"] = "VID"
                    if not existing["duration"] and item["duration"]:
                        existing["duration"] = item["duration"]
                    if not existing["aria_label"] and item["aria_label"]:
                        existing["aria_label"] = item["aria_label"]
            return added

        harvest_now()
        stale_steps = 0
        step_idx = 0

        while stale_steps < max_stale_steps:
            step_idx += 1
            prev_count = len(harvested)
            info = page.evaluate(SCROLL_STEP_JS, 760)
            page.wait_for_timeout(900)
            added = harvest_now()

            at_bottom = (info["after"] + info["clientHeight"]) >= (info["scrollHeight"] - 40)
            moved = abs(info["after"] - info["before"]) > 2

            if added > 0 or (moved and not at_bottom):
                stale_steps = 0
            else:
                stale_steps += 1
                # Wait a bit longer at bottom in case Google Photos lazy-loads next batch
                if at_bottom:
                    page.wait_for_timeout(1400)
                    extra = harvest_now()
                    if extra > 0:
                        stale_steps = 0
                    elif stale_steps % 3 == 0:
                        # Small nudge up and back down to wake IntersectionObserver
                        page.evaluate(SCROLL_STEP_JS, -320)
                        page.wait_for_timeout(500)
                        page.evaluate(SCROLL_STEP_JS, 640)
                        page.wait_for_timeout(1200)
                        if harvest_now() > 0:
                            stale_steps = 0

            if step_idx % 10 == 0 or added > 0 and step_idx <= 5:
                v_cnt = sum(1 for x in harvested.values() if x["media_type"] == "VID")
                i_cnt = len(harvested) - v_cnt
                print(
                    f"  [scroll #{step_idx:03d}] unique={len(harvested)} (VID={v_cnt}, IMG={i_cnt}) "
                    f"pos={int(info['after'])}/{int(info['scrollHeight'])} stale={stale_steps}",
                    flush=True,
                )

        # Final re-harvest pass
        harvest_now()
        browser.close()

    # Re-number cleanly 1, 2, 3...
    items: list[dict[str, Any]] = []
    for idx, entry in enumerate(harvested.values(), start=1):
        items.append(
            {
                "id": idx,
                "media_type": entry["media_type"],
                "duration": entry["duration"],
                "aria_label": entry["aria_label"],
                "item_url": entry["item_url"],
                "base_url": entry["base_url"],
                "thumb_url": f"{entry['base_url']}=w320" if entry["base_url"] else "",
            }
        )
    return album_title, items


# ---------------------------------------------------------------------------
# Thumbnail Downloader + Local OpenCV / imagehash Pre-Filter
# ---------------------------------------------------------------------------

def download_one_thumb(item: dict[str, Any], thumbs_dir: Path, session: requests.Session) -> dict[str, Any]:
    iid = item["id"]
    mtype = item["media_type"]
    base = item.get("base_url", "")
    if not base:
        return {"id": iid, "ok": False, "path": "", "error": "missing_base_url"}

    out_path = thumbs_dir / f"ID_{iid:04d}_{mtype}.jpg"
    if out_path.exists() and out_path.stat().st_size > 200:
        return {"id": iid, "ok": True, "path": str(out_path)}

    for suffix in ("=w320", "=w320-no", "=w320-h320"):
        url = f"{base}{suffix}"
        try:
            resp = session.get(url, headers=DEFAULT_HEADERS, timeout=15)
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if resp.status_code == 200 and len(resp.content) > 200 and ("image" in ctype or resp.content[:2] == b"\xff\xd8"):
                out_path.write_bytes(resp.content)
                return {"id": iid, "ok": True, "path": str(out_path)}
        except Exception:
            continue
    return {"id": iid, "ok": False, "path": "", "error": "download_failed"}


def download_thumbnails(items: list[dict[str, Any]], thumbs_dir: Path, max_workers: int = 12) -> None:
    thumbs_dir.mkdir(parents=True, exist_ok=True)
    print(f"[thumbs] Downloading {len(items)} tiny 320px thumbnails into {thumbs_dir} ...", flush=True)
    session = requests.Session()
    ok_count = 0
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(download_one_thumb, it, thumbs_dir, session) for it in items]
        by_id = {it["id"]: it for it in items}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            done += 1
            it = by_id[res["id"]]
            it["thumb_path"] = res["path"]
            it["thumb_ok"] = res["ok"]
            if res["ok"]:
                ok_count += 1
            if done % 250 == 0 or done == len(items):
                print(f"  [thumbs] {done}/{len(items)} done (ok={ok_count}, disk={dir_size_mb(thumbs_dir):.1f} MB)", flush=True)


def run_local_prefilter(items: list[dict[str, Any]], hash_threshold: int = 6) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """
    Zero-credit local pre-filter:
    1) Laplacian blur variance + mean brightness via OpenCV (drop extreme blur & pitch-black pocket shots).
    2) Perceptual hash (phash) burst deduplication within Hamming distance <= hash_threshold.
       ALWAYS prioritize keeping VID items over duplicate IMG items, and sharpest frame within same type.
    """
    print(f"[filter] Running local OpenCV blur/brightness + imagehash dedup (distance <= {hash_threshold})...", flush=True)

    scored: list[tuple[dict[str, Any], imagehash.ImageHash]] = []
    stats = {
        "total_items": len(items),
        "thumb_missing": 0,
        "dropped_dark": 0,
        "dropped_blur": 0,
        "dropped_duplicate": 0,
        "kept_total": 0,
        "kept_videos": 0,
        "kept_photos": 0,
    }

    for it in items:
        tp = it.get("thumb_path", "")
        if not it.get("thumb_ok") or not tp or not os.path.exists(tp):
            it["filter_status"] = "thumb_missing"
            stats["thumb_missing"] += 1
            continue

        img_bgr = cv2.imread(tp)
        if img_bgr is None:
            it["filter_status"] = "thumb_corrupt"
            stats["thumb_missing"] += 1
            continue

        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        brightness = float(np.mean(gray))
        blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        it["brightness"] = round(brightness, 2)
        it["blur_score"] = round(blur_score, 2)

        is_vid = it["media_type"] == "VID"
        dark_min = 6.0 if is_vid else 10.0
        blur_min = 8.0 if is_vid else 12.0

        if brightness < dark_min:
            it["filter_status"] = "dropped_dark"
            stats["dropped_dark"] += 1
            continue
        if blur_score < blur_min:
            it["filter_status"] = "dropped_blur"
            stats["dropped_blur"] += 1
            continue

        try:
            with Image.open(tp) as pil_im:
                ph = imagehash.phash(pil_im.convert("RGB"))
            it["phash"] = str(ph)
            scored.append((it, ph))
        except Exception:
            it["filter_status"] = "thumb_corrupt"
            stats["thumb_missing"] += 1

    # Prioritize: VID first (1 vs 0), then highest Laplacian sharpness
    scored.sort(key=lambda pair: (1 if pair[0]["media_type"] == "VID" else 0, pair[0].get("blur_score", 0.0)), reverse=True)

    kept_hashes: list[tuple[int, str, imagehash.ImageHash]] = []
    survivors: list[dict[str, Any]] = []

    for it, ph in scored:
        dup_of = None
        for k_id, _k_type, k_ph in kept_hashes:
            if (ph - k_ph) <= hash_threshold:
                dup_of = k_id
                break
        if dup_of is not None:
            it["filter_status"] = "dropped_duplicate"
            it["duplicate_of"] = dup_of
            stats["dropped_duplicate"] += 1
        else:
            it["filter_status"] = "kept"
            kept_hashes.append((it["id"], it["media_type"], ph))
            survivors.append(it)

    # Restore natural album chronological order for contact sheets
    survivors.sort(key=lambda x: x["id"])

    stats["kept_total"] = len(survivors)
    stats["kept_videos"] = sum(1 for x in survivors if x["media_type"] == "VID")
    stats["kept_photos"] = sum(1 for x in survivors if x["media_type"] == "IMG")

    print(
        f"  [filter] Kept {stats['kept_total']}/{stats['total_items']} "
        f"(VID={stats['kept_videos']}, IMG={stats['kept_photos']}) | "
        f"dropped: dark={stats['dropped_dark']}, blur={stats['dropped_blur']}, "
        f"dup={stats['dropped_duplicate']}, missing={stats['thumb_missing']}",
        flush=True,
    )
    return survivors, stats


# ---------------------------------------------------------------------------
# Contact Sheet Generator (6x5 grid, 1920x1600px JPEG, split VID / IMG)
# ---------------------------------------------------------------------------

def render_contact_sheets(
    items: list[dict[str, Any]],
    sheets_dir: Path,
    prefix: str,
) -> list[Path]:
    sheets_dir.mkdir(parents=True, exist_ok=True)
    # Remove old sheets with same prefix
    for old in sheets_dir.glob(f"{prefix}_sheet_*.jpg"):
        old.unlink()

    if not items:
        return []

    font = load_label_font(size=15)
    written: list[Path] = []
    num_sheets = (len(items) + TILES_PER_SHEET - 1) // TILES_PER_SHEET

    for s_idx in range(num_sheets):
        chunk = items[s_idx * TILES_PER_SHEET : (s_idx + 1) * TILES_PER_SHEET]
        sheet = Image.new("RGB", (SHEET_W, SHEET_H), (18, 18, 21))
        draw = ImageDraw.Draw(sheet)

        for t_idx, it in enumerate(chunk):
            col = t_idx % SHEET_COLS
            row = t_idx // SHEET_COLS
            x0 = col * TILE_W
            y0 = row * TILE_H

            # Draw thumbnail into area below label bar
            img_area_h = TILE_H - LABEL_BAR_H
            tp = it.get("thumb_path", "")
            try:
                with Image.open(tp) as raw_im:
                    im = raw_im.convert("RGB")
                    # Aspect-preserving cover-fit into TILE_W x img_area_h
                    iw, ih = im.size
                    scale = max(TILE_W / max(iw, 1), img_area_h / max(ih, 1))
                    nw, nh = int(round(iw * scale)), int(round(ih * scale))
                    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
                    left = max(0, (nw - TILE_W) // 2)
                    top = max(0, (nh - img_area_h) // 2)
                    im = im.crop((left, top, left + TILE_W, top + img_area_h))
                    sheet.paste(im, (x0, y0 + LABEL_BAR_H))
            except Exception:
                draw.rectangle([x0, y0 + LABEL_BAR_H, x0 + TILE_W - 1, y0 + TILE_H - 1], fill=(35, 35, 40))

            # High-contrast label bar at top of each tile
            is_vid = it["media_type"] == "VID"
            accent = (217, 164, 65) if is_vid else (112, 168, 210)
            draw.rectangle([x0, y0, x0 + TILE_W - 1, y0 + LABEL_BAR_H - 1], fill=(14, 14, 17))
            draw.rectangle([x0, y0, x0 + 5, y0 + LABEL_BAR_H - 1], fill=accent)

            dur = it.get("duration", "").strip()
            if is_vid and dur:
                label = f"#{it['id']:04d} | VID {dur}"
            elif is_vid:
                label = f"#{it['id']:04d} | VID"
            else:
                label = f"#{it['id']:04d} | IMG"

            draw.text((x0 + 11, y0 + 5), label, fill=(244, 241, 234), font=font)

            # Subtle tile border
            draw.rectangle([x0, y0, x0 + TILE_W - 1, y0 + TILE_H - 1], outline=(40, 40, 46), width=1)

        out_file = sheets_dir / f"{prefix}_sheet_{s_idx + 1:02d}.jpg"
        sheet.save(out_file, format="JPEG", quality=88, optimize=True)
        written.append(out_file)

    return written


def run_mode_a(args: argparse.Namespace) -> int:
    work_dir = Path(args.work_dir)
    thumbs_dir = work_dir / "gphotos_thumbs"
    sheets_dir = work_dir / "gphotos_sheets"
    index_path = work_dir / "gphotos_index.json"
    work_dir.mkdir(parents=True, exist_ok=True)

    album_title, items = scan_album_playwright(args.scan, max_stale_steps=args.max_stale_steps)
    total_vids = sum(1 for x in items if x["media_type"] == "VID")
    total_imgs = len(items) - total_vids
    print(f"[scan] Finished scanning '{album_title}': total={len(items)} (VID={total_vids}, IMG={total_imgs})", flush=True)

    if not items:
        print("[ERROR] No items harvested from album URL. Verify the shared link is public and accessible.", file=sys.stderr)
        return 1

    download_thumbnails(items, thumbs_dir, max_workers=args.workers)
    survivors, stats = run_local_prefilter(items, hash_threshold=args.hash_distance)

    vid_survivors = [x for x in survivors if x["media_type"] == "VID"]
    img_survivors = [x for x in survivors if x["media_type"] == "IMG"]

    vid_sheets = render_contact_sheets(vid_survivors, sheets_dir, "videos")
    img_sheets = render_contact_sheets(img_survivors, sheets_dir, "photos")

    payload = {
        "album_url": args.scan,
        "album_title": album_title,
        "scanned_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stats": stats,
        "sheets": {
            "videos": [str(p) for p in vid_sheets],
            "photos": [str(p) for p in img_sheets],
        },
        "items": items,
    }
    index_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    thumbs_mb = dir_size_mb(thumbs_dir)
    sheets_mb = dir_size_mb(sheets_dir)
    free_gb = get_free_gb(work_dir)

    print("\n=== MODE A COMPLETE ===", flush=True)
    print(f"Total scanned   : {len(items)} (Videos: {total_vids}, Photos: {total_imgs})", flush=True)
    print(f"Surviving filter: {stats['kept_total']} (Videos: {stats['kept_videos']}, Photos: {stats['kept_photos']})", flush=True)
    print(f"Dropped locally : dark={stats['dropped_dark']}, blur={stats['dropped_blur']}, dup={stats['dropped_duplicate']}, missing={stats['thumb_missing']}", flush=True)
    print(f"Contact sheets  : {len(vid_sheets) + len(img_sheets)} total (videos={len(vid_sheets)}, photos={len(img_sheets)}) -> {sheets_dir}", flush=True)
    print(f"Disk used       : thumbs={thumbs_mb:.2f} MB + sheets={sheets_mb:.2f} MB = {thumbs_mb + sheets_mb:.2f} MB total", flush=True)
    print(f"Free disk space : {free_gb:.2f} GB", flush=True)
    print(f"Master index    : {index_path}", flush=True)
    return 0


# ---------------------------------------------------------------------------
# MODE B: Selective Full-Res Downloader with Disk Safety Guard
# ---------------------------------------------------------------------------

def parse_selected_ids(selected_path: Path) -> list[int]:
    raw = json.loads(selected_path.read_text(encoding="utf-8"))
    out: list[int] = []

    def extract_from_list(lst: list[Any]) -> None:
        for entry in lst:
            if isinstance(entry, int):
                out.append(entry)
            elif isinstance(entry, str) and entry.strip().isdigit():
                out.append(int(entry.strip()))
            elif isinstance(entry, dict) and "id" in entry:
                out.append(int(entry["id"]))

    if isinstance(raw, list):
        extract_from_list(raw)
    elif isinstance(raw, dict):
        for key in ("selected_ids", "selected", "ids", "items", "winners"):
            if isinstance(raw.get(key), list):
                extract_from_list(raw[key])
                break
        if not out:
            for k in raw.keys():
                if str(k).isdigit():
                    out.append(int(k))

    # Preserve order, deduplicate
    seen: set[int] = set()
    unique: list[int] = []
    for iid in out:
        if iid not in seen:
            seen.add(iid)
            unique.append(iid)
    return unique


def is_valid_media_file(path: Path, media_type: str) -> bool:
    if not path.exists() or path.stat().st_size < 1024:
        return False
    head = path.read_bytes()[:32]
    # Reject HTML login/error pages masquerading as downloads
    if head.lstrip().lower().startswith((b"<!doctype", b"<html")):
        return False
    if media_type == "VID":
        proc = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", str(path)],
            capture_output=True,
            text=True,
        )
        return proc.returncode == 0 and bool(proc.stdout.strip())
    # Verify image via Pillow
    try:
        with Image.open(path) as im:
            im.verify()
        return True
    except Exception:
        return False


def download_direct_stream(
    url: str,
    dest_path: Path,
    media_type: str,
    min_free_gb: float,
    session: requests.Session,
) -> tuple[bool, str]:
    tmp_path = dest_path.with_suffix(dest_path.suffix + ".part")
    try:
        with session.get(url, headers=DEFAULT_HEADERS, stream=True, allow_redirects=True, timeout=60) as resp:
            if resp.status_code != 200:
                return False, f"http_{resp.status_code}"
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if "text/html" in ctype:
                return False, "html_response"

            written = 0
            with open(tmp_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=1024 * 1024):
                    if not chunk:
                        continue
                    f.write(chunk)
                    written += len(chunk)
                    # Periodically enforce disk safety guard mid-stream
                    if written % (16 * 1024 * 1024) < (1024 * 1024):
                        if get_free_gb(dest_path.parent) < min_free_gb:
                            f.close()
                            tmp_path.unlink(missing_ok=True)
                            return False, "disk_limit_reached"

        tmp_path.replace(dest_path)
        if is_valid_media_file(dest_path, media_type):
            return True, "ok"
        dest_path.unlink(missing_ok=True)
        return False, "invalid_media"
    except Exception as exc:
        tmp_path.unlink(missing_ok=True)
        return False, str(exc)


def download_via_playwright_fallback(item: dict[str, Any], dest_path: Path) -> tuple[bool, str]:
    from playwright.sync_api import sync_playwright

    item_url = item.get("item_url", "")
    if not item_url:
        return False, "missing_item_url"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
            context = browser.new_context(
                accept_downloads=True,
                user_agent=DEFAULT_HEADERS["User-Agent"],
                viewport={"width": 1280, "height": 800},
            )
            page = context.new_page()
            page.goto(item_url, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(2000)

            dl_obj = None
            try:
                with page.expect_download(timeout=30000) as dl_info:
                    btn = page.locator('[aria-label*="Download" i], [data-tooltip*="Download" i]')
                    if btn.count() > 0:
                        btn.first.click()
                    else:
                        page.keyboard.press("Shift+d")
                dl_obj = dl_info.value
            except Exception as exc:
                browser.close()
                return False, f"playwright_trigger_failed: {exc}"

            dl_obj.save_as(str(dest_path))
            browser.close()

        if is_valid_media_file(dest_path, item["media_type"]):
            return True, "ok_playwright"
        dest_path.unlink(missing_ok=True)
        return False, "playwright_invalid_media"
    except Exception as exc:
        return False, f"playwright_error: {exc}"


def run_mode_b(args: argparse.Namespace) -> int:
    index_path = Path(args.work_dir) / "gphotos_index.json"
    if not index_path.exists():
        print(f"[ERROR] Index file not found: {index_path}. Run --scan first.", file=sys.stderr)
        return 1

    selected_path = Path(args.download_selected)
    if not selected_path.exists():
        print(f"[ERROR] Selected IDs file not found: {selected_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    index_data = json.loads(index_path.read_text(encoding="utf-8"))
    by_id = {int(it["id"]): it for it in index_data.get("items", [])}
    selected_ids = parse_selected_ids(selected_path)

    print(
        f"[download] Selected {len(selected_ids)} item(s) -> {out_dir} "
        f"(min_free_gb={args.min_free_gb:.2f} GB, current_free={get_free_gb(out_dir):.2f} GB)",
        flush=True,
    )

    session = requests.Session()
    downloaded_bytes = 0
    ok_list: list[str] = []
    failed_list: list[tuple[int, str]] = []
    aborted_low_disk = False

    for pos, iid in enumerate(selected_ids, start=1):
        free_gb = get_free_gb(out_dir)
        if free_gb < args.min_free_gb:
            print(
                f"\n[SAFETY STOP] Free disk space ({free_gb:.2f} GB) dropped below "
                f"--min-free-gb ({args.min_free_gb:.2f} GB). Stopping immediately!",
                file=sys.stderr,
                flush=True,
            )
            aborted_low_disk = True
            break

        item = by_id.get(iid)
        if not item:
            print(f"  [{pos}/{len(selected_ids)}] ID #{iid:04d} not found in index, skipping.", flush=True)
            failed_list.append((iid, "not_in_index"))
            continue

        mtype = item["media_type"]
        ext = ".mp4" if mtype == "VID" else ".jpg"
        dest_path = out_dir / f"ID_{iid:04d}_{mtype}{ext}"

        if dest_path.exists() and is_valid_media_file(dest_path, mtype):
            sz = dest_path.stat().st_size
            downloaded_bytes += sz
            ok_list.append(dest_path.name)
            print(f"  [{pos}/{len(selected_ids)}] Already present & verified: {dest_path.name} ({sz / 1048576:.1f} MB)", flush=True)
            continue

        base = item.get("base_url", "")
        dl_url = f"{base}=dv" if mtype == "VID" else f"{base}=d"
        print(f"  [{pos}/{len(selected_ids)}] Downloading {dest_path.name} (free={free_gb:.2f} GB)...", flush=True)

        ok, reason = download_direct_stream(dl_url, dest_path, mtype, args.min_free_gb, session) if base else (False, "no_base_url")
        if reason == "disk_limit_reached":
            print(
                f"\n[SAFETY STOP] Disk space hit --min-free-gb ({args.min_free_gb:.2f} GB) while downloading {dest_path.name}.",
                file=sys.stderr,
                flush=True,
            )
            aborted_low_disk = True
            break

        if not ok:
            print(f"    direct failed ({reason}), trying Playwright fallback...", flush=True)
            ok, reason = download_via_playwright_fallback(item, dest_path)

        if ok and dest_path.exists():
            sz = dest_path.stat().st_size
            downloaded_bytes += sz
            ok_list.append(dest_path.name)
            print(f"    [OK] {dest_path.name} ({sz / 1048576:.2f} MB, method={reason})", flush=True)
        else:
            failed_list.append((iid, reason))
            print(f"    [FAIL] ID #{iid:04d} ({reason})", flush=True)

    total_mb = downloaded_bytes / (1024 ** 2)
    total_gb = downloaded_bytes / (1024 ** 3)
    rem_gb = get_free_gb(out_dir)

    print("\n=== MODE B SUMMARY ===", flush=True)
    print(f"Verified playable: {len(ok_list)}/{len(selected_ids)}", flush=True)
    print(f"Failed/skipped   : {len(failed_list)}", flush=True)
    print(f"Total downloaded : {total_mb:.1f} MB ({total_gb:.2f} GB)", flush=True)
    print(f"Remaining free   : {rem_gb:.2f} GB", flush=True)
    if failed_list:
        print(f"Failures         : {failed_list}", flush=True)
    return 2 if aborted_low_disk else (0 if ok_list else 1)


def main() -> int:
    parser = argparse.ArgumentParser(description="Storage-Safe Google Photos Smart Culler (Zero AI Credits).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--scan", type=str, help="Shared Google Photos album URL to scan (Mode A).")
    group.add_argument("--download-selected", type=str, help="Path to selected_ids.json to download (Mode B).")

    parser.add_argument("--work-dir", type=str, default="./work", help="Working directory (default: ./work).")
    parser.add_argument("--output", type=str, default="./raw_clips", help="Output folder for Mode B (default: ./raw_clips).")
    parser.add_argument("--min-free-gb", type=float, default=3.0, help="Disk safety guard threshold in GB (default: 3.0).")
    parser.add_argument("--hash-distance", type=int, default=6, help="pHash dedup distance threshold (default: 6).")
    parser.add_argument("--workers", type=int, default=12, help="Parallel thumbnail download threads (default: 12).")
    parser.add_argument("--max-stale-steps", type=int, default=12, help="Scroll attempts with no new items before stop.")
    args = parser.parse_args()

    if args.scan:
        return run_mode_a(args)
    return run_mode_b(args)


if __name__ == "__main__":
    raise SystemExit(main())
