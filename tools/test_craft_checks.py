#!/usr/bin/env python3
"""Self-test for validator checks 13-15. Builds tiny fixtures in a temp folder and confirms that good
input passes and each specific fault is caught. Run: python3 tools/test_craft_checks.py"""
import copy, json, sys, tempfile
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_score as bs
import music_analysis as ma
import validate_film_build as v

_analyze, _seen = ma.analyze, {}
def cached(x):                                   # the same stem is checked many times; measure it once
    k = (len(x), float(np.abs(x[::97]).sum())); _seen.setdefault(k, None); _seen[k] = _seen[k] or _analyze(x); return _seen[k]
_decode, _files = ma.decode, {}
def cached_decode(p, side=False):
    k = (str(p), p.stat().st_mtime_ns); _files[k] = _files[k] if k in _files else _decode(p, side); return _files[k]
ma.analyze, ma.decode = cached, cached_decode

SR = bs.SR; rng = np.random.default_rng(3)

def tone(notes, dur, rate, bright, gain=.2):
    """A small synthetic cue: chord, pulse rate and brightness decide its colour."""
    t = np.arange(int(dur * SR)) / SR; x = sum(np.sin(2 * np.pi * f * k * t) / k ** (2.6 - bright) for f in notes for k in range(1, 7))
    e = .35 + .65 * np.exp(-((t * rate) % 1) * 5) if rate else .8 + .2 * np.sin(2 * np.pi * .1 * t)
    return np.repeat((x / np.abs(x).max() * e * gain)[:, None], 2, 1).astype(np.float32)

def main():
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "film_09_test"; [(d / p).mkdir(parents=True) for p in ("project/motion", "project/scripts", "project/timelines", "audio/stems", "m")]
        cues = [("a", "curious", (220, 277, 330), 4, 1.6, "open"), ("b", "kinetic", (147, 185, 220), 8, 2.2, "hit"), ("c", "intimate", (110, 131, 165), 0, .2, "drop"), ("e", "payoff", (196, 247, 294), 2, 1.2, "swell")]
        for n, _, notes, r, b, _ in cues: bs.write(d / f"m/{n}.wav", tone(notes, 52, r, b))
        sheet = dict(duration_sec=200, cues=[dict(id=n, t0=i * 50, t1=i * 50 + 50, file=f"m/{n}.wav", mood=m, instrumental=True, bridge_in=dict(type=b)) for i, (n, m, *_, b) in enumerate(cues)], drops=[dict(t=70, dur=1.4, why="test"), dict(t=170, dur=1.2, why="test")])
        man = dict(look="papercut", pose_fps=12, fps=24, graphic_motion_blur=False, layer_roles=[0, 1, 2, 3, 4, 5], z_depths=[-600, 0, 120, 500], camera_still_samples=0, simultaneous_entrances_max=1, tracking_transitions=[], sfx_events=[dict(t=.3, kind="paper_rip"), dict(t=.9, kind="card_thud")])
        plan = dict(fps=24, total_duration_sec=200, shots=[dict(id="S1", tl_start=0, dur_sec=20, tl_end=20, source="x.mp4"), dict(id="G1", tl_start=20, dur_sec=4, tl_end=24, source="project/motion/M1.mp4", type="editorial_motion", is_editorial_motion=True)])
        side, cs, stems = d / "project/motion/M1.motion.json", d / "project/timelines/music_cues.json", d / "audio/stems"
        side.write_text(json.dumps(man)); cs.write_text(json.dumps(sheet))
        ev = bs.motion_events(plan, d / "project/motion"); mus, fx = bs.build(sheet, d, ev); bs.write(stems / "music.wav", mus); bs.write(stems / "sfx.wav", fx); (stems / "sfx_events.json").write_text(json.dumps(ev))
        bs.write(d / "flat.wav", np.tile(tone((220, 277, 330), 10, 4, 1.6), (20, 1)))
        results = []
        def run(name, want, p=plan, stem=None, strict=True, only="all"):
            r = v.ValidationResult()                  # only: which of the three checks this case exercises
            if only in ("all", "motion"): v.check_motion_craft(p, d, strict, r)
            if only in ("all", "music"): v.check_music_variety(p, d, stem or stems / "music.wav", cs, strict, r)
            if only in ("all", "sfx"): v.check_micro_sfx(p, d, stems / "sfx.wav", strict, r)
            got = " | ".join(r.errors); ok = (not r.errors) if want is None else (want in got); results.append(ok)
            print(("ok   " if ok else "WRONG"), name, "" if ok else f"-> wanted {want!r}, got {got!r}")
        def fault(name, want, path, change, only):
            keep = path.read_text(); o = json.loads(keep); change(o); path.write_text(json.dumps(o)); run(name, want, only=only); path.write_text(keep)
        run("good film passes", None)
        run("flat loop is blocked", "FLAT SCORE", stem=d / "flat.wav", only="music")
        run("missing stem is blocked", "no music stem", stem=d / "none.wav", only="music")
        fault("smooth 24 fps graphics", "not on twos", side, lambda o: o.update(pose_fps=24), only="motion")
        fault("flat collage", "flat, 3 layer jobs", side, lambda o: o.update(layer_roles=[0, 2, 5]), only="motion")
        fault("motion blur on graphics", "motion blur is on", side, lambda o: o.update(graphic_motion_blur=True), only="motion")
        fault("camera stops", "camera stops", side, lambda o: o.update(camera_still_samples=3), only="motion")
        fault("everything enters at once", "same frame", side, lambda o: o.update(simultaneous_entrances_max=5), only="motion")
        fault("transition without reason", "without a reason", side, lambda o: o.update(tracking_transitions=[dict(t=1, why="")]), only="motion")
        fault("silent movement", "movements are silent", side, lambda o: o["sfx_events"].append(dict(t=2.5, kind="paper_rip")), only="sfx")
        fault("unbridged cue", "no written bridge", cs, lambda o: o["cues"][2].pop("bridge_in"), only="music")
        fault("vocals not ruled out", "not confirmed instrumental", cs, lambda o: o["cues"][1].pop("instrumental"), only="music")
        fault("effect listed but inaudible", "cannot be heard", stems / "sfx_events.json", lambda o: o.append(dict(t=100, kind="paper_rip")), only="sfx")
        p2 = copy.deepcopy(plan); p2["shots"][0].update(transition="paper_peel", tl_start=5); run("silent transition", "transition has no sound", p=p2, only="sfx")
        z = d / "project/scripts/r.py"; z.write_text("vf='zoom" + "pan=z=1.1'"); run("zoompan in a project script", "banned FFmpeg zoompan", only="motion"); z.unlink()
        side.rename(side.with_suffix(".bak")); run("graphic from an unknown renderer", "no .motion.json", only="motion"); run("same fault only warns on an old film", None, strict=False, only="motion"); side.with_suffix(".bak").rename(side)
        v.LEGACY_CRAFT_FILMS = 3; L = v.craft_is_strict; ok = (L(Path("film_02_x"), {}, "auto"), L(Path("film_03_x"), dict(craft_version=2), "auto"), L(Path("film_06"), {}, "auto")) == (False, True, True); results.append(ok); print("ok   " if ok else "WRONG", "old films warn, opted-in and new films block")
    print(f"{sum(results)}/{len(results)} passed"); return 0 if all(results) else 1

if __name__ == "__main__": raise SystemExit(main())
