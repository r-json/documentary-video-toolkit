#!/usr/bin/env python3
"""Bake the 6 neutral distressed paper textures (assets/textures/paper_0..5.jpg) the engine cycles
behind every scene. Seeded, so re-running gives the same files. Looks tint them; keep them neutral."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = Path(__file__).resolve().parents[4] / "assets/textures"
W, H = 1600, 900

def cloud(rng, cells):
    a = Image.fromarray((rng.random((max(2, cells * H // W), cells)) * 255).astype(np.uint8))
    return np.asarray(a.resize((W, H), Image.BICUBIC), float) / 255 - .5

def paper(i):
    r = np.random.default_rng(100 + i)
    v = 226 + 13 * cloud(r, 5) + 9 * cloud(r, 17) + 7 * cloud(r, 70) + r.normal(0, 4.2, (H, W))
    f = Image.new("L", (W, H), 128); d = ImageDraw.Draw(f)                 # cotton fibres
    for _ in range(900):
        x, y, a, n = r.random() * W, r.random() * H, r.random() * 6.28, r.integers(8, 42)
        p = [(x, y)]
        for _ in range(4):
            a += r.normal(0, .5); x += np.cos(a) * n / 4; y += np.sin(a) * n / 4; p.append((x, y))
        d.line(p, fill=int(128 + r.choice([-1, 1]) * r.integers(10, 38)), width=1)
    v += (np.asarray(f.filter(ImageFilter.GaussianBlur(.6)), float) - 128) * .7
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(2 + i % 3):                                             # soft fold lines: light side, dark side
        a, c = r.random() * 3.14, (r.random() * W, r.random() * H)
        s = (xx - c[0]) * np.sin(a) - (yy - c[1]) * np.cos(a) + 14 * cloud(r, 9)
        v += 9 * np.exp(-((s - 2) / 3) ** 2) - 11 * np.exp(-((s + 2) / 4) ** 2)
    e = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) + 60 * cloud(r, 12)
    v -= 20 * np.exp(-np.maximum(e, 0) / 70)                                # handled edges
    if i in (2, 5):                                                        # two carry a faint halftone
        a = .4; u, w = xx * np.cos(a) + yy * np.sin(a), -xx * np.sin(a) + yy * np.cos(a)
        v -= 7 * (np.cos(u * .9) * np.cos(w * .9) > .45) * (cloud(r, 4) > 0)
    return Image.fromarray(np.clip(v, 0, 255).astype(np.uint8))

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for i in range(6):
        paper(i).save(OUT / f"paper_{i}.jpg", quality=84)
    print(sum(p.stat().st_size for p in OUT.glob("*.jpg")) // 1024, "KB in", OUT)
