#!/usr/bin/env python3
"""
tools/music_analysis.py — measures how alive a score is (numpy + ffmpeg only).

Used two ways:
  1. Reference study:  music_analysis.py --side video_audio.webm [--json out.json]
     Narration is mixed to the centre, so L-R leaves mostly the music bed.
  2. Our own films:    music_analysis.py film_XX/audio/stems/music.wav
     tools/validate_film_build.py imports analyze() for the MUSIC_VARIETY check.

It reports section changes (timbre + harmony novelty), drop pockets, level contour and
how each change is bridged. It hears change, not quality: it cannot tell good music from
bad, and on a reference mix wide sound effects leak into the side channel.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")   # small matrices: threads only add contention
import numpy as np  # noqa: E402

SR = 11000
HOP = SR // 20          # 50 ms frames
NFFT = 1024
FLOOR_DB = -90.0


def decode(path: Path, side: bool = False) -> np.ndarray:
    pan = "pan=mono|c0=0.5*c0-0.5*c1" if side else "pan=mono|c0=0.5*c0+0.5*c1"
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-threads", "1", "-i", str(path), "-vn",
        "-af", f"aformat=channel_layouts=stereo,{pan}", "-ar", str(SR), "-f", "f32le", "pipe:1"])
    return np.frombuffer(raw, dtype=np.float32)


def _features(x: np.ndarray):
    """Per-frame level (dB), 24 log-band spectrum, 12-bin chroma, spectral flux."""
    n = max(1, 1 + (len(x) - NFFT) // HOP)
    win = np.hanning(NFFT).astype(np.float32)
    freqs = np.fft.rfftfreq(NFFT, 1 / SR)
    edges = np.geomspace(60, 5400, 25)
    band = np.clip(np.digitize(freqs, edges) - 1, -1, 24)
    B = np.stack([(band == b).astype(np.float32) for b in range(24)], 1)
    tonal = (freqs > 80) & (freqs < 2500)
    pc = np.zeros(len(freqs), int)
    pc[1:] = np.round(12 * np.log2(freqs[1:] / 440.0)).astype(int) % 12
    C = np.stack([((pc == k) & tonal).astype(np.float32) for k in range(12)], 1)
    lev, bands, chroma, flux = [], [], [], []
    prev = None
    for a in range(0, n, 1200):
        idx = np.arange(a, min(n, a + 1200))[:, None] * HOP + np.arange(NFFT)
        idx = np.minimum(idx, len(x) - 1)
        fr = x[idx]
        lev.append(10 * np.log10((fr ** 2).mean(1) + 1e-9))
        m = np.abs(np.fft.rfft(fr * win, axis=1)).astype(np.float32)
        bands.append(np.log1p(20 * (m ** 2) @ B))
        chroma.append(m @ C)
        lm = np.log1p(50 * m)
        d = np.diff(lm, axis=0, prepend=prev if prev is not None else lm[:1])
        flux.append(np.maximum(d, 0).mean(1))
        prev = lm[-1:]
    return tuple(np.concatenate(v) for v in (lev, bands, chroma, flux))


def _median(v: np.ndarray, w: int) -> np.ndarray:
    pad = np.pad(v, w // 2, mode="edge")
    return np.median(np.lib.stride_tricks.sliding_window_view(pad, w // 2 * 2 + 1), axis=1)


def analyze(x: np.ndarray, kernel_sec: float = 14.0, thr: float = 0.62) -> dict:
    dur = len(x) / SR
    if dur < 4:
        return {"duration_sec": round(dur, 2), "error": "too short"}
    lev, bands, chroma, flux = _features(x)
    act = np.percentile(lev, 90)                 # how loud the score is when it plays
    silent = lev < max(act - 32, -72)

    # --- section changes: compare the mean colour of the 14 s before and after each point ---
    q = 10                                        # 0.5 s blocks
    nb = len(lev) // q
    blk = lambda v: v[:nb * q].reshape(nb, q, -1).mean(1)
    B, C, Ld = blk(bands), blk(chroma), blk(lev)[:, 0]
    B = B - B.mean(1, keepdims=True)              # shape only, so a volume ride is not a new cue
    B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-6
    C /= np.linalg.norm(C, axis=1, keepdims=True) + 1e-6
    on = blk(flux)[:, 0]
    k = max(4, int(kernel_sec * 2))
    desc = lambda sl, o: np.concatenate([B[sl][o].mean(0), 0.35 * C[sl][o].mean(0)])
    nov = np.zeros(nb)
    ok = Ld > max(act - 32, -72)
    for i in range(4, nb - 4):
        a, b = slice(max(0, i - k), i), slice(i, min(nb, i + k))
        oa, ob = ok[a], ok[b]
        if oa.sum() < 3 or ob.sum() < 3:
            nov[i] = 0.5 if oa.mean() != ob.mean() and (oa.sum() < 3) != (ob.sum() < 3) else 0
            continue
        da, db_ = on[a][oa].mean(), on[b][ob].mean()
        nov[i] = np.linalg.norm(desc(a, oa) - desc(b, ob)) + 0.25 * abs(np.log((da + 1e-3) / (db_ + 1e-3)))
    changes, last = [], -99
    for i in np.argsort(-nov):
        if nov[i] < thr:
            break
        if all(abs(i - j) >= 20 for j, _ in changes):      # 10 s minimum section
            changes.append((int(i), float(nov[i])))
    changes.sort()
    # distinct movements: a section that sounds like an earlier one is a return, not a new cue
    edges, seen = [0] + [i for i, _ in changes] + [nb], []
    for a, b in zip(edges, edges[1:]):
        o = ok[a:b]
        if o.sum() >= 6:
            d = desc(slice(a, b), o)
            if all(np.linalg.norm(d - e) > thr * 0.8 for e in seen):
                seen.append(d)

    # --- drop pockets: music falls >= 12 dB below its surroundings, then returns ---
    base = np.repeat(_median(lev[::q], 48), q)[:len(lev)]          # 24 s local median
    low = (lev < base - 12) | silent
    pockets, i = [], 0
    while i < len(low):
        if low[i]:
            j = i
            while j < len(low) and (low[j] or low[j:j + 4].any()):
                j += 1
            L = (j - i) / 20
            if 0.5 <= L <= 8 and i > 40 and j < len(low) - 40:
                pockets.append([round(i / 20, 2), round(L, 2)])
            i = j
        i += 1

    # --- how each change is bridged ---
    onset = flux > _median(flux, 41) + 2.5 * np.std(flux)
    fine = []
    for i, s in changes:
        c = i * q
        w = slice(max(0, c - 30), min(len(lev), c + 30))
        dip = np.median(lev[max(0, c - 160):max(1, c - 40)]) - lev[w].min()
        hits = np.flatnonzero(onset[w])
        pre = lev[max(0, c - 40):c]
        slope = np.polyfit(np.arange(len(pre)) / 20, pre, 1)[0] if len(pre) > 20 else 0
        kind = ("drop_out" if dip >= 12 else "riser" if slope >= 3.0 else
                "hit" if len(hits) else "blend")
        fine.append({"t": round(i / 2, 1), "strength": round(s, 2), "bridge": kind})

    r = _median(lev, 41)[::20]                    # 1 s smoothed contour
    live = r[r > max(act - 32, -72)]
    cuts = [0.0] + [f["t"] for f in fine] + [dur]
    seg = np.diff(cuts)
    kinds = {k_: sum(f["bridge"] == k_ for f in fine) for k_ in ("drop_out", "riser", "hit", "blend")}
    return {
        "duration_sec": round(dur, 2),
        "section_count": len(fine) + 1,
        "distinct_movements": len(seen),
        "max_novelty": round(float(nov.max()), 2),
        "changes_per_min": round(len(fine) / dur * 60, 2),
        "median_section_sec": round(float(np.median(seg)), 1),
        "longest_section_sec": round(float(seg.max()), 1),
        "drop_pockets": pockets,
        "pockets_per_min": round(len(pockets) / dur * 60, 2),
        "silent_pct": round(float(silent.mean() * 100), 1),
        "contour_range_db": round(float(np.percentile(live, 95) - np.percentile(live, 10)), 1) if len(live) else 0.0,
        "contour_std_db": round(float(live.std()), 2) if len(live) else 0.0,
        "bridges": kinds,
        "changes": fine,
    }


def onset_times(x: np.ndarray, z: float = 2.0) -> np.ndarray:
    """Accent times in seconds (50 ms grid): local flux peaks well above their surroundings."""
    f = _features(x)[3]
    m = _median(f, 41)
    pk = (f[1:-1] > f[:-2]) & (f[1:-1] >= f[2:]) & (f[1:-1] > m[1:-1] + z * np.std(f))
    return (np.flatnonzero(pk) + 1) / 20 + NFFT / SR / 2


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("audio", type=Path)
    p.add_argument("--side", action="store_true", help="analyze L-R (reference mixes with centred narration)")
    p.add_argument("--json", type=Path)
    a = p.parse_args()
    r = analyze(decode(a.audio, a.side))
    s = json.dumps(r, indent=1)
    a.json.write_text(s + "\n") if a.json else print(s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
