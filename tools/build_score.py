#!/usr/bin/env python3
"""
tools/build_score.py — turns a cue sheet into a music stem and a tactile effects stem.

  build_score.py film_XX/project/timelines/music_cues.json --motion film_XX/project/motion --plan .../final_edit_plan.json --out film_XX/audio/stems

Every cue change is a written event, never two unrelated fades. music_cues.json:
{ "duration_sec": 600, "energy_arc": "curious > kinetic > intimate > payoff",
  "cues": [ {"id":"c1","t0":0,"t1":48,"file":"music/..","offset":12,"mood":"curious","gain_db":0,"instrumental":true,
             "bridge_in":{"type":"open"}},
            {"id":"c2","t0":48,"t1":95,"file":"..","mood":"kinetic","instrumental":true,"bridge_in":{"type":"hit"}} ],
  "drops": [ {"t":131.2,"dur":1.4,"why":"before 'nobody came'"} ],
  "sfx":   [ {"t":12.4,"kind":"paper_rip","gain_db":-24,"for":"S014"} ] }

bridge_in.type (t0 is the instant the new cue speaks; put it on a cut or a word):
  drop     old cue stops dead, `gap` 0.8-2.5 s of room and voice, new cue enters at t0
  hit      low muted thump lands on t0; old cue is choked, new cue starts on the hit
  swell    the new cue's own opening, reversed, rises into t0 (same key by construction)
  ambient  a real sound (`file`, e.g. train, rain) or shaped air covers the handover
  overlap  equal-power crossfade; only for cues that share a key: say so with "shared_key": true
  open     first cue only
mood: curious | kinetic | intimate | payoff | silence. A `silence` cue has no file and is a real choice.
instrumental: true means someone listened to the whole excerpt: no singing, humming, choir or voice-like pads.
Stems are unducked: the film's own mixer ducks music.wav under the voice, then masters to -14 LUFS.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000
MOODS = {"curious": -3, "kinetic": 0, "intimate": -7, "payoff": 2, "silence": 0}   # resting level: the score breathes even before you ride gain_db
BRIDGES = ("open", "drop", "hit", "swell", "ambient", "overlap")
db = lambda v: 10 ** (v / 20)


def die(m):
    sys.exit("build_score: " + m)


def load(path, off, dur):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, off)), "-t", str(dur), "-i", str(path), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()
    if p.returncode or len(x) < SR // 4:
        die(f"cannot read {path} at {off}s: {p.stderr.decode()[-200:]}")
    return x


def level(x, target):
    r = np.sqrt((x[:len(x) // 4800 * 4800].reshape(-1, 4800, 2) ** 2).mean((1, 2)))
    return x * (db(target) / (np.sqrt((np.sort(r)[len(r) // 2:] ** 2).mean()) + 1e-9))


def ramp(n, up=True):
    r = np.sin(np.linspace(0, np.pi / 2, max(1, n)))[:, None].astype(np.float32)
    return r if up else r[::-1]


def put(bus, x, t):
    i = round(t * SR); a, b = max(0, i), min(len(bus), i + len(x))
    if b > a:
        bus[a:b] += x[a - i:b - i]


# --- tactile effects, shaped from noise and low sines: nothing to license -----------------------
def shaped(n, lo, hi, rng):
    f = np.fft.rfftfreq(n, 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.stack([np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * g, n) for _ in range(2)], 1)


def foley(kind, seed=0):
    rng = np.random.default_rng([seed, sum(map(ord, kind))]); v = 1 + .12 * rng.uniform(-1, 1)
    T = lambda d: np.arange(int(d * v * SR)) / SR
    hump = lambda t, p=1.: np.sin(np.pi * t / t[-1]) ** p
    hit = lambda t, a, d: np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)
    def crackle(t, rate):                       # many tiny fibres letting go, unevenly
        e = np.zeros(len(t)); k = rng.integers(0, len(t), int(rate * t[-1])); e[k] = rng.exponential(1, len(k))
        return np.convolve(e, np.exp(-np.arange(400) / 90), "same")
    if kind == "paper_rip": t = T(.42); e = hump(t, .5) * (.25 + crackle(t, 260)); s = (900, 7000)
    elif kind == "paper_slide": t = T(.38); e = hump(t, 1.4) * (1 + .3 * crackle(t, 50)); s = (900, 3400)
    elif kind == "paper_fold": t = T(.30); e = hit(t, .02, .05) + .7 * hit(np.maximum(0, t - .13), .004, .03) * (t > .13); s = (1200, 5200)
    elif kind == "page_flip": t = T(.40); e = hump(t, 2) * (.6 + .4 * np.sin(2 * np.pi * 17 * t) ** 2); s = (500, 3800)
    elif kind == "marker_sweep": t = T(.45); e = hump(t, .6) * (1 + .3 * np.sin(2 * np.pi * 29 * t)); s = (1300, 4200)
    elif kind == "pencil_scratch": t = T(.42); e = hump(t, .5) * (.35 + np.abs(np.sin(2 * np.pi * 7 * t)) ** 1.5); s = (2200, 6200)
    elif kind == "shutter": t = T(.12); e = hit(t, .001, .005) + .7 * hit(np.maximum(0, t - .035), .001, .007) * (t > .035); s = (1000, 5600)
    elif kind == "soft_click": t = T(.05); e = hit(t, .001, .006); s = (1500, 4800)
    elif kind == "soft_pop": t = T(.09); e = hit(t, .002, .012); s = (300, 1500)
    elif kind == "card_thud": t = T(.22); e = hit(t, .002, .022); s = (160, 1500)
    elif kind == "air_whoosh": t = T(.75); e = hump(t, 2.2); s = (160, 950)
    elif kind == "sub_thump": t = T(.6); return level_peak(np.repeat((np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t / .05)) * .05)) * hit(t, .006, .13))[:, None], 2, 1))
    else: die(f"unknown effect '{kind}'")
    x = shaped(len(t), *s, rng) * e[:, None]
    if kind in ("card_thud", "soft_pop"): x = x / np.abs(x).max() + (np.sin(2 * np.pi * (92 if kind == "card_thud" else 210) * t) * hit(t, .003, .035))[:, None] * .8
    n = min(240, len(x) // 4); x[:n // 4] *= ramp(n // 4); x[-n:] *= ramp(n, False)
    return level_peak(x)


def level_peak(x):
    return (x / np.abs(x).max()).astype(np.float32)


PEAK = dict(paper_rip=-20, paper_slide=-24, paper_fold=-22, page_flip=-23, marker_sweep=-24, pencil_scratch=-27, shutter=-22, soft_click=-26, soft_pop=-25, card_thud=-20, air_whoosh=-25, sub_thump=-16)


def check(sheet):
    C, bad = sheet["cues"], []
    for i, c in enumerate(C):
        b = c.get("bridge_in", {}); k = b.get("type")
        if c.get("mood") not in MOODS: bad.append(f"{c['id']}: mood must be one of {list(MOODS)}")
        if k not in BRIDGES or (k == "open") != (i == 0): bad.append(f"{c['id']}: needs a real bridge_in, got {k!r}")
        if k == "drop" and not .8 <= b.get("gap", 1.4) <= 2.5: bad.append(f"{c['id']}: drop gap must be 0.8-2.5 s")
        if k == "overlap" and not b.get("shared_key"): bad.append(f"{c['id']}: overlap needs shared_key: true (checked by ear), otherwise choose another bridge")
        if i and c["t0"] < C[i - 1]["t1"] - .01: bad.append(f"{c['id']}: starts before {C[i-1]['id']} ends; bridges handle the overlap")
        if c.get("mood") != "silence" and not c.get("file"): bad.append(f"{c['id']}: no file")
        if c.get("mood") != "silence" and c.get("instrumental") is not True: bad.append(f"{c['id']}: listen to it, then set instrumental: true")
    return bad


def build(sheet, root, events):
    bad = check(sheet)
    if bad: die("\n  ".join(["cue sheet problems:"] + bad))
    N = int(sheet["duration_sec"] * SR); mus = np.zeros((N, 2), np.float32); fx = np.zeros_like(mus); C = sheet["cues"]
    for i, c in enumerate(C):
        b = c["bridge_in"]; k = b["type"]; nx = C[i + 1]["bridge_in"] if i + 1 < len(C) else None; nk = nx["type"] if nx else "end"
        end_t = C[i + 1]["t0"] if nx else c["t1"]
        if k == "hit": put(fx, foley("sub_thump", i) * db(b.get("gain_db", -15)), c["t0"])
        if k == "ambient":
            d = b.get("dur", 3.0); a = load(root / b["file"], b.get("offset", 0), d) if b.get("file") else shaped(int(d * SR), 140, 1400, np.random.default_rng(i)).astype(np.float32)
            t = np.linspace(0, 1, len(a)); put(fx, level(a * (np.sin(np.pi * t) ** 1.5)[:, None].astype(np.float32), b.get("gain_db", -27)), c["t0"] - d * .55)
        if c["mood"] == "silence": continue
        lead = {"overlap": b.get("dur", 3.0) / 2, "ambient": 1.0}.get(k, 0)
        tail = {"drop": -nx.get("gap", 1.4) if nk == "drop" else 0, "overlap": nx.get("dur", 3.0) / 2 if nk == "overlap" else 0, "ambient": .8, "hit": .05, "swell": .1}.get(nk, 0)
        x = level(load(root / c["file"], c.get("offset", 0) - lead, end_t + tail - c["t0"] + lead), -20 + MOODS[c["mood"]] + c.get("gain_db", 0))
        fi = int({"open": .8, "overlap": b.get("dur", 3.0), "ambient": 2.0, "drop": .06, "hit": .01, "swell": .05}[k] * SR)
        fo = int({"drop": .09, "hit": .08, "swell": 1.6, "ambient": 1.8, "overlap": nx.get("dur", 3.0) if nx else 0, "end": 3.0, "open": 0}[nk] * SR)
        fi, fo = min(fi, len(x) // 2), min(fo, len(x) // 2); head = x[:int(b.get("dur", 2.0) * SR)].copy()
        x[:fi] *= ramp(fi)
        if fo: x[-fo:] *= ramp(fo, False)
        put(mus, x, c["t0"] - lead)
        if k == "swell": put(mus, head[::-1] * (np.linspace(0, 1, len(head)) ** 2.4)[:, None].astype(np.float32) * .8, c["t0"] - len(head) / SR)
    for d in sheet.get("drops", []):            # stripped to nothing inside a cue, back on the next beat
        a, e, n = int(d["t"] * SR), int((d["t"] + d["dur"]) * SR), int(.07 * SR); g = np.ones((N, 1), np.float32); g[a:e] = 0; g[max(0, a - n):a] = ramp(n, False)[-(a - max(0, a - n)):]; g[e:e + n] = ramp(n)[:len(g[e:e + n])]; mus *= g
    for i, e in enumerate(events): put(fx, foley(e["kind"], i) * db(e.get("gain_db", PEAK.get(e["kind"], -24))), e["t"])
    return mus, fx


def motion_events(plan, folder):
    """Film-time effects for every graphic, read from the .motion.json the renderer wrote."""
    out = []
    for s in plan.get("shots", plan.get("segments", [])):
        if not (s.get("is_editorial_motion") or s.get("motion_archetype")): continue
        m = Path(folder) / (Path(str(s.get("source", ""))).stem + ".motion.json")
        if m.exists():
            a = s.get("in_sec", 0)
            out += [dict(t=round(s["tl_start"] + e["t"] - a, 3), kind=e["kind"], **{"for": s.get("id")}) for e in json.loads(m.read_text())["sfx_events"] if 0 <= e["t"] - a < s["dur_sec"]]
    return out


def write(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_s24le", str(path)], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cues", type=Path); p.add_argument("--plan", type=Path); p.add_argument("--motion", type=Path); p.add_argument("--out", type=Path, required=True); p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    a = p.parse_args(); sheet = json.loads(a.cues.read_text())
    ev = list(sheet.get("sfx", [])) + (motion_events(json.loads(a.plan.read_text()), a.motion) if a.plan and a.motion else [])
    ev.sort(key=lambda e: e["t"]); mus, fx = build(sheet, a.root, ev); a.out.mkdir(parents=True, exist_ok=True)
    write(a.out / "music.wav", mus); write(a.out / "sfx.wav", fx)
    (a.out / "sfx_events.json").write_text(json.dumps(ev, indent=1) + "\n"); print(f"{len(sheet['cues'])} cues, {len(sheet.get('drops', []))} drops, {len(ev)} effects -> {a.out}")


if __name__ == "__main__":
    main()
