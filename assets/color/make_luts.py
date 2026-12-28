#!/usr/bin/env python3
"""Write warm_negative_film.cube from a formula. Nothing here is sampled from another LUT.

  python3 assets/color/make_luts.py            rewrite the file
Change the numbers in LOOKS to make your own look, or drop in any Rec.709 .cube under the same file name."""
from pathlib import Path
import numpy as np

N = 33
LOOKS = {  # toe = lifted black, contrast = S-curve amount, warm/cool = split tone, sat = colour strength, density = darker rich colours
    "warm_negative_film": dict(toe=0.022, contrast=0.35, warm=(0.034, -0.004, -0.022), cool=(-0.004, -0.004, 0.012), sat=0.94, density=0.08),
}

def look(rgb, toe, contrast, warm, cool, sat, density):
    luma = lambda c: c @ np.array([0.2126, 0.7152, 0.0722])
    s = rgb * rgb * (3 - 2 * rgb)                                   # smoothstep S-curve
    x = rgb + (s - rgb) * contrast
    y = luma(x)[:, None]
    x = y + (x - y) * sat
    chroma = (x.max(1) - x.min(1))[:, None]
    x = x * (1 - density * chroma)                                  # saturated colours get denser, not brighter
    hi, lo = np.clip(y, 0, 1) ** 1.5, (1 - np.clip(y, 0, 1)) ** 2
    ends = 4 * np.clip(y * (1 - y), 0, 0.25)                        # keep pure black and white neutral
    x = x + ends * (hi * np.array(warm) * 1.6 + lo * np.array(cool) * 1.6)
    return np.clip(toe + x * (0.985 - toe), 0, 1)

def main():
    g = np.linspace(0, 1, N)
    b, gr, r = np.meshgrid(g, g, g, indexing="ij")                  # .cube order: red changes fastest
    grid = np.stack([r.ravel(), gr.ravel(), b.ravel()], 1)
    for name, p in LOOKS.items():
        rows = "\n".join("%.6f %.6f %.6f" % tuple(v) for v in look(grid, **p))
        Path(__file__).with_name(name + ".cube").write_text(f'TITLE "{name}"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n{rows}\n')
        print("wrote", name + ".cube")

if __name__ == "__main__":
    main()
