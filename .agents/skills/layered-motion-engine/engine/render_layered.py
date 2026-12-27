#!/usr/bin/env python3
"""Render a layered 3D scene (see engine.js) frame by frame, and write what is really in it.

  render_layered.py scene.js --out M1.mp4 --sheet            storyboard: 12 frames, seconds not minutes
  render_layered.py scene.js --out M1.mp4 --draft            640x360 rough cut to judge rhythm
  render_layered.py scene.js --out M1.mp4                    1080p master + M1.motion.json for the validator
  --look 1-5|name  --accent '#D64531'  --cues cues.json  --images dir  --fps 24  --pose 12  --procs 2
  --range 4 5.2    render only part (seconds)                --alpha   transparent .mov to lay over live film

cues.json: [{"w":"hill","s":1.92,"e":2.3}, ...] local word times taken from vo_master_transcript.json."""
import argparse, base64, hashlib, io, json, math, multiprocessing as mp, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
LOOKS = ["bw_archival", "colour_collage", "colour_print", "papercut", "full_3d"]

def open_page(p, a):
    b = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none", "--disable-gpu"])
    pg = b.new_page(viewport=dict(width=1920, height=1080)); errs = []
    imgs = {f.stem: f for f in sorted(Path(a.images).iterdir()) if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")} if a.images else {}
    def serve(route):
        u = route.request.url.split("scene.local", 1)[1]; k = u.rsplit("/", 1)[-1]
        f = (ROOT / "assets/fonts/editorial" / k if u.startswith("/fonts/") else ROOT / "assets/textures" / k if u.startswith("/tex/") else
             imgs.get(Path(k).stem, HERE / "none") if u.startswith("/img/") else Path(a.scene) if u == "/scene.js" else HERE / k)
        route.fulfill(path=str(f)) if f.is_file() else route.abort()
    pg.route("**/*", serve); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://scene.local/index.html")
    if a.alpha:   # laid over live film: no paper ground, no light or vignette on the footage
        pg.add_style_tag(content="html,body{background:transparent!important}#ground,#light,#vig,#grain{display:none!important}")
    rep = pg.evaluate("s=>setup(s)", dict(look=a.look, accent=a.accent, pose=a.pose, images={k: f"/img/{f.name}" for k, f in imgs.items()},
                                          cues=json.loads(Path(a.cues).read_text()) if a.cues else []))
    if a.alpha: rep.update(overlay=True, layer_roles=[r for r in rep['layer_roles'] if r not in (0, 5)])
    if errs: raise SystemExit("scene error: " + "; ".join(errs))
    return b, pg, rep

def shot(pg, cdp, t, alpha):
    pg.evaluate("t=>{seek(t);return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}", t)
    return pg.screenshot(type="png", omit_background=True) if alpha else base64.b64decode(cdp.send("Page.captureScreenshot", dict(format="jpeg", quality=95))["data"])

def optics(w, h, fps):
    """Edge-only colour fringing: the red and blue split is merged in through a mask with a clear centre."""
    r = f"hypot((X-{w/2})/{w/2}\\,(Y-{h/2})/{h/2})"; s = max(1, round(w / 960))
    return (f"scale={w}:{h}:flags=lanczos,format=gbrp,split[a][b];[b]rgbashift=rh={s}:bh=-{s}[c];"
            f"nullsrc=s={w}x{h}:r={fps}:d=1,trim=end_frame=1,format=gbrp,geq=r='255*clip(({r}-0.72)/0.5\\,0\\,1)':g='255*clip(({r}-0.72)/0.5\\,0\\,1)':b='255*clip(({r}-0.72)/0.5\\,0\\,1)',loop=-1:1:0,setpts=N/{fps}/TB[m];"
            f"[a][c][m]maskedmerge,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p")

def part(job):
    a, f0, f1, out = job; w, h = (640, 360) if a.draft else (1920, 1080)
    enc = ["-c:v", "qtrle", "-pix_fmt", "argb"] if a.alpha else ["-filter_complex", optics(w, h, a.fps), "-c:v", "libx264", "-preset", "veryfast" if a.draft else "medium", "-crf", "24" if a.draft else "14",
           "-threads", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    with sync_playwright() as p:
        b, pg, _ = open_page(p, a); cdp = pg.context.new_cdp_session(pg)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "png" if a.alpha else "mjpeg", "-framerate", str(a.fps), "-i", "-", *enc, "-frames:v", str(f1 - f0), "-r", str(a.fps), out], stdin=subprocess.PIPE)
        for f in range(f0, f1): ff.stdin.write(shot(pg, cdp, f / a.fps, a.alpha))
        ff.stdin.close(); rc = ff.wait(); b.close()
    if rc: raise SystemExit(f"ffmpeg failed on {out}")

def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("scene"); q.add_argument("--out", required=True); q.add_argument("--look", default="2"); q.add_argument("--accent"); q.add_argument("--cues"); q.add_argument("--images")
    q.add_argument("--fps", type=int, default=24); q.add_argument("--pose", type=float); q.add_argument("--procs", type=int, default=2); q.add_argument("--range", type=float, nargs=2)
    for f in ("sheet", "draft", "alpha"): q.add_argument("--" + f, action="store_true")
    a = q.parse_args(); a.look = LOOKS[int(a.look) - 1] if a.look.isdigit() else a.look; out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    a.pose = a.pose or (15 if a.fps == 30 else 12)   # 30 fps cannot hold 12 evenly (3-2-3-2), so step on twos there too
    if a.alpha: out = out.with_suffix(".mov")
    with sync_playwright() as p:
        b, pg, rep = open_page(p, a)
        if a.sheet:
            cdp = pg.context.new_cdp_session(pg); S = Image.new("RGB", (4 * 640, 3 * 360)); r0, r1 = a.range or (0, rep["duration_sec"])
            for i in range(12):
                t = r0 + (r1 - r0) * (i + .5) / 12; im = Image.open(io.BytesIO(shot(pg, cdp, t, False))).convert("RGB").resize((640, 360), Image.LANCZOS)
                ImageDraw.Draw(im).text((8, 6), f"{t:.2f}s", fill="white", stroke_width=2, stroke_fill="black"); S.paste(im, (i % 4 * 640, i // 4 * 360))
            s = out.with_name(out.stem + "_sheet.jpg"); S.save(s, quality=88); print(s)
        b.close()
    print(json.dumps({k: v for k, v in rep.items() if k != "sfx_events"}))
    if a.sheet: return
    r0, r1 = a.range or (0, rep["duration_sec"]); n0, n1 = round(r0 * a.fps), round(r1 * a.fps); size = math.ceil((n1 - n0) / a.procs)
    jobs = [(a, f, min(n1, f + size), str(out.with_name(f"_{out.stem}_{f:05d}{out.suffix}"))) for f in range(n0, n1, size)]
    with mp.Pool(a.procs) as pool: pool.map(part, jobs, 1)
    lst = out.with_name(f"_{out.stem}.txt"); lst.write_text("".join(f"file '{Path(j[3]).name}'\n" for j in jobs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(lst), "-c", "copy", str(out)], check=True)
    for f in [lst, *(Path(j[3]) for j in jobs)]: f.unlink()
    if not a.draft and not a.range:
        rep.update(fps=a.fps, file=out.name, sha256=hashlib.sha256(out.read_bytes()).hexdigest(), scene=Path(a.scene).name)
        out.with_suffix(".motion.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(out)

if __name__ == "__main__": main()
