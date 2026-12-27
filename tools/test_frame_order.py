#!/usr/bin/env python3
"""Self-test: the renderer's video filter must pass every frame through once, in order, at 24 and 30 fps."""
import io, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/layered-motion-engine/engine"))
from render_layered import optics

W, H, ok = 320, 180, True
for fps, n in ((24, 40), (30, 60)):
    want = np.linspace(10, 240, n).round()
    frames = []
    for v in want:
        b = io.BytesIO(); Image.new("RGB", (W, H), (int(v),) * 3).save(b, "JPEG", quality=95); frames.append(b.getvalue())
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-", "-filter_complex", optics(W, H, fps),
                        "-frames:v", str(n), "-r", str(fps), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], input=b"".join(frames), capture_output=True)
    got = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)[:, 80:100, 150:170].mean((1, 2, 3))
    good = len(got) == n and np.abs(got - want).max() < 3
    ok &= good; print("ok   " if good else "WRONG", f"{fps} fps: {len(got)} of {n} frames, largest difference {np.abs(got[:n] - want[:len(got)]).max():.1f}", r.stderr.decode()[:200])
sys.exit(not ok)
