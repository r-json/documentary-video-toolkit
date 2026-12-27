// Layered 3D editorial engine. Every frame is a pure function of t; nothing runs on its own.
// World units are pixels: at z=0 with the camera at z=P, one unit is one screen pixel.
// Graphics are posed "on twos" (POSE fps, crisp, no motion blur). The camera runs at full frame rate.
const W = 1920, H = 1080, P = 1600;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const E = {
  expo: x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(x)), quint: x => 1 - Math.pow(1 - clamp(x), 5),
  cubic: x => 1 - Math.pow(1 - clamp(x), 3), in3: x => clamp(x) ** 3,
  inout: x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2 },
  // paper landing: one small overshoot that dies away, never a cartoon bounce
  land: x => { x = clamp(x); return x >= 1 ? 1 : 1 - Math.exp(-6.2 * x) * Math.cos(7.2 * x) },
};
// seeded randomness: same id + same step = same value, on every run and in every process
const rnd = (s, i = 0) => { let h = 2166136261; for (const c of s + '|' + i) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; h = Math.imul(h, 1540483477); return ((h ^ h >>> 15) >>> 0) / 4294967296 };
const noise = (s, x) => { const i = Math.floor(x), f = x - i, k = f * f * (3 - 2 * f); return lerp(rnd(s, i), rnd(s, i + 1), k) - .5 };

const lum = h => { const n = parseInt(h.slice(1), 16); return (.3 * (n >> 16) + .59 * (n >> 8 & 255) + .11 * (n & 255)) / 255 };
// --- Look presets. ground/card/ink are the palette; each film changes only `accent`. ---
const LOOKS = {
  bw_archival:   { n: 1, tones: ['#A9A59C','#6E6B65','#D8D5CC','#C4C0B7','#8F8B83','#4A4743'], ground: '#CFCBC2', card: '#ECE9E1', ink: '#161514', accent: '#F2C94C', deep: '#2A2927', photo: 'grayscale(1) contrast(1.22) brightness(.98)', type: 'EdSerif', tex: .95, light: .50, vig: .42 },
  colour_collage:{ n: 2, tones: ['#B9AE84','#7F8455','#7FA3A6','#DCCDAA','#B7A580','#8C7453'], ground: '#E9DDC4', card: '#F6EEDC', ink: '#1E1A16', accent: '#D64531', deep: '#7C6A4E', photo: 'saturate(.92) contrast(1.06)', type: 'EdCond', tex: .8, light: .34, vig: .26 },
  colour_print:  { n: 3, tones: ['#A9BDC9','#2A5C8A','#D9CDB2','#DAD7CC','#AEB4B4','#3A4A57'], ground: '#E4E2DA', card: '#F7F5EE', ink: '#14202B', accent: '#D64531', deep: '#2A5C8A', photo: 'saturate(.72) contrast(1.16)', type: 'EdSerif', tex: .7, light: .2, vig: .2, dots: 1 },
  papercut:      { n: 4, tones: ['#A7A27C','#7F8455','#7FA3A6','#C7B898','#A89878','#8C7453'], ground: '#D9C7A4', card: '#EFE3C9', ink: '#2A211A', accent: '#C8452C', deep: '#6D5638', photo: 'saturate(.85) contrast(1.05)', type: 'EdCond', tex: 1, light: .46, vig: .32 },
  full_3d:       { n: 5, tones: ['#8F8A76','#5F6650','#6F8C90','#B8A98B','#8D7F66','#6B563D'], ground: '#B9AD98', card: '#EFE8D8', ink: '#1B1815', accent: '#E5B84B', deep: '#3A342C', photo: 'saturate(.88) contrast(1.08)', type: 'EdSerif', tex: .85, light: .55, vig: .38 },
};

const S = { els: [], cam: [], trans: [], sfx: [], cues: [], dur: 6, look: LOOKS.colour_collage, lookName: 'colour_collage', pose: 12, drift: 1, img: {} };
let stage, world, grainC, films = [];
const css = (n, o) => { for (const k in o) n.style[k] = o[k]; return n };
const el = (tag, cls, par, o = {}) => { const n = document.createElement(tag); if (cls) n.className = cls; if (par) par.appendChild(n); return css(n, o) };
const svgNS = 'http://www.w3.org/2000/svg';
const sv = (tag, at, par) => { const n = document.createElementNS(svgNS, tag); for (const k in at) n.setAttribute(k, at[k]); if (par) par.appendChild(n); return n };

// Local time the n-th spoken `word` starts. A missing cue stops the build, so nothing lands on a guess.
function at(word, n = 1) { let k = 0; for (const c of S.cues) if (c.w.toLowerCase() === word.toLowerCase() && ++k === n) return c.s; throw Error(`no spoken cue "${word}" #${n}`) }

// Torn outline (percent polygon). rough in px. sides: which edges are ripped; others stay knife-cut.
function torn(id, w, h, rough = 9, sides = 'trbl') {
  const q = [], step = 13, j = (s, i) => (noise(id + s, i * .21) * 1.5 + noise(id + s + 'f', i * 1.3) * .7) * rough;
  const run = (s, len, f) => { const n = Math.max(3, Math.round(len / step)); for (let i = 0; i < n; i++) q.push(f(i / n * len, sides.includes(s) ? Math.abs(j(s, i)) : 0)) };
  run('t', w, (a, d) => [a, d]); run('r', h, (a, d) => [w - d, a]); run('b', w, (a, d) => [w - a, h - d]); run('l', h, (a, d) => [d, h - a]);
  return q;
}
const poly = (q, w, h) => 'polygon(' + q.map(p => `${(p[0] / w * 100).toFixed(2)}% ${(p[1] / h * 100).toFixed(2)}%`).join(',') + ')';

/* add({ id, layer:0-5, x,y,z, w,h, rx,ry,rz, html|text|img|draw, fill, torn, sides, shadow,
         enter:{at,how,dur,sfx}, exit:{at,dur}, marks:[...] })
   x,y,z = centre of the element in the world. layer = its job in the depth stack (see SKILL).
   how: drop | slide | unfold | peel | rip | pop | set (set = already there at the first frame) */
function add(o) {
  const L = S.look, n = el('div', 'el', world), id = o.id || 'e' + S.els.length;
  o = { id, layer: 2, x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, w: 400, h: 300, jit: 1, marks: [], ...o, enter: { at: 0, how: 'set', dur: .5, ...(o.enter || {}) } };
  css(n, { width: o.w + 'px', height: o.h + 'px', left: -o.w / 2 + 'px', top: -o.h / 2 + 'px' });
  const lift = o.shadow === undefined ? (o.layer === 2 || o.layer === 4 ? 1 : 0) : o.shadow;
  const sh = el('div', 'fill', n);                              // shadow wraps the clipped paper, so it follows the torn edge
  if (lift) sh.style.filter = `drop-shadow(${5 * lift}px ${7 * lift}px ${3 * lift}px rgba(20,14,8,.30)) drop-shadow(${16 * lift}px ${24 * lift}px ${20 * lift}px rgba(20,14,8,.26))`;
  const body = el('div', 'fill', sh);
  if (o.torn) {                                                 // white paper core shows where the sheet was ripped
    const a = torn(id, o.w, o.h, o.torn * .55, o.sides), b = torn(id + 'in', o.w, o.h, o.torn * 1.7, o.sides);
    el('div', 'fill', body, { background: '#FBF8F1', clipPath: poly(a, o.w, o.h) });
    o.face = el('div', 'fill', body, { clipPath: poly(b, o.w, o.h), background: o.fill || L.card });
  } else o.face = el('div', 'fill', body, o.fill ? { background: o.fill } : {});
  if (o.clip) css(o.face, { clipPath: o.clip });
  if (o.img) { const im = S.img[o.img]; if (!im) throw Error('image not loaded: ' + o.img); const i = im.cloneNode(); i.className = 'fill'; css(i, { objectFit: o.fit || 'cover', objectPosition: o.pos || '50% 50%', filter: o.filter ?? L.photo }); o.face.appendChild(i) }
  if ((o.fill || o.torn) && o.paper !== 0) el('div', 'fill', o.face, { backgroundImage: `url(/tex/paper_${Math.floor(rnd(id) * 6)}.jpg)`, backgroundSize: o.w > 1500 || o.h > 850 ? '100% 100%' : '1600px 900px', backgroundPosition: o.w > 1500 || o.h > 850 ? '0 0' : `${-rnd(id, 1) * Math.max(0, 1600 - o.w)}px ${-rnd(id, 2) * Math.max(0, 900 - o.h)}px`, mixBlendMode: 'multiply', opacity: (o.paper ?? .55) * L.tex });
  if (L.dots && o.img) el('div', 'fill dots', o.face);
  if (o.html) { const h = el('div', 'fill', o.face); h.innerHTML = o.html }
  if (o.text !== undefined) {
    const t = el('div', 'txt', o.face, { fontFamily: o.font || L.type, fontSize: (o.size || 90) + 'px', color: o.color || L.ink, textAlign: o.align || 'center', letterSpacing: (o.track || 0) + 'px', lineHeight: o.lead || .98 });
    o.words = [];                                               // words can arrive one at a time on spoken cues
    String(o.text).split('\n').forEach((ln, i) => { if (i) el('br', '', t); ln.split(' ').forEach((w, k) => { if (k) t.appendChild(document.createTextNode(' ')); const s = el('span', 'w', t); s.textContent = w; o.words.push(s) }) });
  }
  if (o.svg) { const s = sv('svg', { viewBox: `0 0 ${o.w} ${o.h}`, class: 'fill' }, o.face); o.svg(s, sv) }
  o.node = n; o.body = body; o.m = o.marks.map(m => mark(o, m)); S.els.push(o);
  if (o.enter.how !== 'set' && o.enter.sfx !== null) S.sfx.push({ t: o.enter.at + (o.enter.how === 'drop' ? o.enter.dur * .3 : 0), kind: o.enter.sfx || { drop: 'card_thud', slide: 'paper_slide', unfold: 'paper_fold', peel: 'page_flip', rip: 'paper_rip', pop: 'soft_pop' }[o.enter.how], id });
  if (o.exit) S.sfx.push({ t: o.exit.at, kind: o.exit.sfx || 'paper_slide', id });
  (o.wordsAt || []).forEach((t, i) => { if (o.wordSfx !== null) S.sfx.push({ t, kind: o.wordSfx || 'soft_click', id: id + ':' + i }) });
  return o;
}

/* Hand-made marks. They are children of the thing they mark, so they stay in its perspective.
   {type:'circle|underline|highlight|arrow|note', x,y,w,h (px in the element), at, dur, color} */
function mark(o, m) {
  m = { dur: .55, color: m.type === 'note' && lum(S.look.accent) > .5 ? S.look.ink : S.look.accent, at: 0, ...m }; const id = o.id + m.type + m.x + m.y;
  if (m.type === 'note') { const t = el('div', 'txt note', o.body, { left: m.x + 'px', top: m.y + 'px', width: (m.w || 600) + 'px', height: 'auto', display: 'block', fontFamily: m.font || 'EdHand', fontSize: (m.size || 64) + 'px', color: m.color, textAlign: 'left', transform: `rotate(${m.rz ?? -3}deg)` }); t.textContent = m.text; m.n = t }
  else if (m.type === 'highlight') { m.n = el('div', '', o.body, { position: 'absolute', left: m.x + 'px', top: m.y + 'px', width: m.w + 'px', height: m.h + 'px', background: m.color, mixBlendMode: 'multiply', opacity: m.op ?? .5 }) }
  else {
    const s = sv('svg', { viewBox: `0 0 ${o.w} ${o.h}`, class: 'fill' }, o.body); s.style.overflow = 'visible'; let d = '';
    if (m.type === 'circle') { const cx = m.x + m.w / 2, cy = m.y + m.h / 2, N = 46; for (let i = 0; i <= N; i++) { const a = -2.2 + i / N * 6.75, g = 1 + noise(id, i * .16) * .12 + i / N * .045; d += (i ? 'L' : 'M') + (cx + Math.cos(a) * m.w / 2 * g).toFixed(1) + ' ' + (cy + Math.sin(a) * m.h / 2 * g).toFixed(1) } }
    if (m.type === 'underline') for (let i = 0; i <= 20; i++) d += (i ? 'L' : 'M') + (m.x + i / 20 * m.w) + ' ' + (m.y + noise(id, i * .35) * 9 - i * .25).toFixed(1);
    if (m.type === 'arrow') { const c = [(m.x + m.x2) / 2 + (m.y2 - m.y) * .28, (m.y + m.y2) / 2 - (m.x2 - m.x) * .28]; for (let i = 0; i <= 24; i++) { const u = i / 24, v = 1 - u; d += (i ? 'L' : 'M') + (v * v * m.x + 2 * u * v * c[0] + u * u * m.x2 + noise(id, i * .3) * 4).toFixed(1) + ' ' + (v * v * m.y + 2 * u * v * c[1] + u * u * m.y2).toFixed(1) } const a = Math.atan2(m.y2 - c[1], m.x2 - c[0]); for (const k of [2.6, -2.6]) d += `M${m.x2} ${m.y2}L${m.x2 + Math.cos(a + k) * 34} ${m.y2 + Math.sin(a + k) * 34}` }
    m.p = [1, .55].map((q, i) => sv('path', { d, fill: 'none', stroke: m.color, 'stroke-width': (m.lw || 8) * q, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', opacity: i ? .55 : .95, transform: i ? 'translate(2.5 3)' : '' }, s)); m.len = m.p[0].getTotalLength(); m.id = id;
  }
  S.sfx.push({ t: m.at, kind: m.sfx || { highlight: 'marker_sweep', note: 'pencil_scratch' }[m.type] || 'pencil_scratch', id: o.id + ':' + m.type });
  return m;
}

// Camera: keys [[t,{x,y,z,rx,ry,rz}, ease?], ...]; z is distance from the z=0 plane (P = 1:1).
const camera = (...keys) => { S.cam = keys };
/* track(cutTime, dur): a real move between two sets that share this world. Give the camera keys either side of it;
   speed and blur both peak on the cut. Use only where the argument, place or chapter changes. */
const track = (t, dur = .9, o = {}) => { S.trans.push({ t, dur, blur: 15, why: '', ...o }); S.sfx.push({ t: t - dur * .35, kind: 'air_whoosh', id: 'track' }, { t, kind: 'sub_thump', id: 'track' }) };
function camAt(t) {
  let v = { x: 0, y: 0, z: P, rx: 0, ry: 0, rz: 0, ...(S.cam[0] ? S.cam[0][1] : {}) };
  for (let i = 1; i < S.cam.length; i++) { const [t0, a0] = S.cam[i - 1], [t1, to, e] = S.cam[i]; if (t <= t0) break; const k = (e || (x => { x = clamp(x); return x * x * (3 - 2 * x) }))(clamp((t - t0) / (t1 - t0))); for (const q in to) v[q] = lerp(v[q], to[q], k) }
  const d = S.drift;                                            // the hand that never fully rests
  v.x += d * (11 * Math.sin(t * .73 + .4) + 5 * Math.sin(t * 1.61)); v.y += d * (7 * Math.sin(t * .59 + 1.7) + 3 * Math.sin(t * 1.37));
  v.z += d * 14 * Math.sin(t * .47 + .9); v.ry += d * .38 * Math.sin(t * .53 + .2); v.rx += d * .24 * Math.sin(t * .67 + 2.1); v.rz += d * .10 * Math.sin(t * .41);
  return v;
}

function seek(t) {
  const step = Math.floor(t * S.pose + 1e-6), tp = step / S.pose, c = camAt(t);
  world.style.transform = `translateZ(${P}px) rotateZ(${-c.rz}deg) rotateX(${-c.rx}deg) rotateY(${-c.ry}deg) translate3d(${-c.x}px,${-c.y}px,${-c.z}px)`;
  let blur = 0; for (const k of S.trans) blur = Math.max(blur, k.blur * Math.exp(-(((t - k.t) / (k.dur * .13)) ** 2)));
  stage.style.filter = blur > .4 ? `blur(${blur.toFixed(2)}px)` : 'none';
  for (const o of S.els) {
    const e = o.enter, k = (tp - e.at) / e.dur, x = o.exit ? E.in3((tp - o.exit.at) / (o.exit.dur || .35)) : 0;
    if ((k < 0 && e.how !== 'set') || x >= 1 || (o.until && tp >= o.until)) { o.node.style.display = 'none'; continue }
    o.node.style.display = '';
    let dx = 0, dy = 0, dz = 0, rx = 0, ry = 0, rz = 0, sc = 1, clip = 'none', org = '50% 50%';
    const q = E.land(k), h = e.how;
    if (h === 'drop') { dz = (1 - E.cubic(k * 1.8)) * 420; rz = (1 - q) * (rnd(o.id, 7) > .5 ? 9 : -9); dy = (1 - E.cubic(k * 1.8)) * -90 }
    if (h === 'slide') { const a = e.from ?? (o.x < 0 ? 180 : 0), r = (1 - q) * (e.dist || 900); dx = Math.cos(a * Math.PI / 180) * r; dy = Math.sin(a * Math.PI / 180) * r; rz = (1 - q) * 5 }
    if (h === 'unfold') { rx = (1 - q) * -92; org = e.org || '50% 100%' }
    if (h === 'peel') { ry = (1 - q) * 96; org = '0% 50%' }
    if (h === 'pop') sc = .72 + .28 * q;
    if (h === 'rip' && k < 1) { const u = uneven(o.id, k), pts = [[-2, -4]], N = 16; for (let i = 0; i <= N; i++) pts.push([u * 106 + noise(o.id + 'r', i * .9 + step * .37) * 9 * (1 - u * .4), i / N * 108 - 4]); pts.push([-2, 104]); clip = 'polygon(' + pts.map(p => p[0].toFixed(2) + '% ' + p[1].toFixed(2) + '%').join(',') + ')' }
    if (x) { dy += x * (o.exit.dy ?? 700); rz += x * 7 }
    const j = o.jit && o.layer > 1 ? o.jit : 0;                 // paper nudged by hand between exposures
    if (o.node._s !== step || x || k < 1.2) {
      o.node.style.transformOrigin = org;
      o.node.style.transform = `translate3d(${o.x + dx + j * (rnd(o.id, step) - .5) * 1.5}px,${o.y + dy + j * (rnd(o.id + 'y', step) - .5) * 1.5}px,${o.z + dz}px) rotateY(${o.ry + ry}deg) rotateX(${o.rx + rx}deg) rotateZ(${o.rz + rz + j * (rnd(o.id + 'a', step) - .5) * .22}deg) scale(${sc})`;
      o.body.style.clipPath = clip; o.node._s = step;
      if (o.words && o.wordsAt) o.words.forEach((s, i) => { const wt = o.wordsAt[Math.min(i, o.wordsAt.length - 1)], a = (tp - wt) / .33; s.style.visibility = a < 0 ? 'hidden' : 'visible'; s.style.transform = `translateY(${(1 - E.land(a)) * .34}em) rotate(${(1 - E.land(a)) * (i % 2 ? 4 : -4)}deg)` });
      if (o.step) o.step(tp, o, step);
    }
    for (const m of o.m) {
      const a = (tp - m.at) / m.dur, u = uneven(m.id || o.id + m.type, a);
      if (m.p) m.p.forEach((p, i) => { p.style.visibility = a <= 0 ? 'hidden' : 'visible'; p.style.strokeDasharray = `${m.len * clamp(u - i * .02)} ${m.len * 2}` });
      else if (m.type === 'highlight') { const N = 7, pts = [[0, 6]]; for (let i = 0; i <= N; i++) pts.push([u * 100 + noise(o.id + 'h', i * 1.7 + step * .5 * (a < 1)) * 3.2, i / N * 100]); pts.push([.6, 94]); m.n.style.clipPath = 'polygon(' + pts.map(p => clamp(p[0], 0, 100).toFixed(2) + '% ' + p[1].toFixed(1) + '%').join(',') + ')'; m.n.style.visibility = a <= 0 ? 'hidden' : 'visible' }
      else { m.n.style.visibility = a <= 0 ? 'hidden' : 'visible'; m.n.style.clipPath = `inset(-20% ${(1 - u) * 100}% -20% -5%)` }
    }
  }
  // Layer 0: the ground changes sheet 2.5 times a second, flipped so six papers read as many more
  const s0 = Math.floor(t * 2.5); films.forEach((f, i) => { f.style.opacity = i === s0 % 6 ? S.look.tex : 0; f.style.transform = `scale(${rnd('fx', s0) > .5 ? -1 : 1},${rnd('fy', s0) > .5 ? -1 : 1})` });
  css(grainC, { backgroundPosition: `${Math.floor(rnd('g', step) * 512)}px ${Math.floor(rnd('h', step) * 512)}px` });
}
// Progress of a hand: quick, hesitant, quick. Monotonic, never a clean curve.
const uneven = (id, a) => { a = clamp(a); if (a === 0 || a === 1) return a; return clamp(E.inout(a) * .55 + a * .45 + noise(id + 'u', a * 6) * .13 * Math.sin(a * Math.PI)) };

async function setup(spec) {
  Object.assign(S, { cues: spec.cues || [], pose: spec.pose || 12, lookName: spec.look || 'colour_collage' }); S.look = { ...LOOKS[S.lookName] };
  if (!LOOKS[S.lookName]) throw Error('unknown look ' + S.lookName); if (spec.accent) S.look.accent = spec.accent;
  for (const f of ['EdSerif', 'EdItalic', 'EdSans', 'EdCond', 'EdMono', 'EdHand', 'EdMarker']) { await document.fonts.load('40px ' + f); if (!document.fonts.check('40px ' + f)) throw Error('font did not load: ' + f) }
  await Promise.all(Object.entries(spec.images || {}).map(async ([k, u]) => { const i = new Image(); i.src = u; await i.decode(); S.img[k] = i }));
  stage = document.getElementById('stage'); world = document.getElementById('world'); document.documentElement.style.setProperty('--ink', S.look.ink); document.documentElement.style.setProperty('--accent', S.look.accent);
  document.getElementById('ground').style.background = S.look.ground;
  films = [...Array(6)].map((_, i) => el('div', 'fill', document.getElementById('ground'), { backgroundImage: `url(/tex/paper_${i}.jpg)`, backgroundSize: 'cover', mixBlendMode: 'multiply' }));
  await Promise.all([...Array(6)].map(async (_, i) => { const m = new Image(); m.src = `/tex/paper_${i}.jpg`; await m.decode() }));
  const g = document.createElement('canvas'); g.width = g.height = 512; const x = g.getContext('2d'), d = x.createImageData(512, 512); let s = 7; for (let i = 0; i < d.data.length; i += 4) { s = s * 16807 % 2147483647; const v = s / 2147483647 * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255 } x.putImageData(d, 0, 0);
  grainC = css(document.getElementById('grain'), { backgroundImage: `url(${g.toDataURL()})` });
  css(document.getElementById('light'), { background: `radial-gradient(ellipse 85% 95% at 30% 18%, rgba(255,244,220,${S.look.light * .42}), rgba(255,244,220,0) 55%), linear-gradient(112deg, rgba(0,0,0,0) 45%, rgba(24,16,8,${S.look.light * .5}))` });
  css(document.getElementById('vig'), { background: `radial-gradient(ellipse 74% 78% at 50% 50%, rgba(0,0,0,0) 60%, rgba(16,10,4,${S.look.vig}))` });
  window.SCENE(S, { add, camera, track, at, E, rnd, noise, torn, poly, el, sv, lerp, clamp, W, H, P }); await document.fonts.ready; seek(0); return report();
}
// What is really in the scene, for the validator. Measured from the build, not declared by the author.
function report() {
  let mn = 1e9, still = 0; for (let t = 0; t < S.dur - .25; t += .25) { const a = camAt(t), b = camAt(t + .25), v = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z) / .25 + 20 * Math.hypot(b.rx - a.rx, b.ry - a.ry) / .25; mn = Math.min(mn, v); still += v < 1.5 }
  const roles = [...new Set([0, 5, ...S.els.map(e => e.layer)])].sort(), ats = S.els.filter(e => e.enter.how !== 'set').map(e => e.enter.at).sort((a, b) => a - b);
  return { engine: 'layered-editorial-3d', look: S.lookName, look_number: S.look.n, accent: S.look.accent, duration_sec: S.dur, pose_fps: S.pose, graphic_motion_blur: false,
    layer_roles: roles, z_depths: [...new Set(S.els.map(e => Math.round(e.z)))].sort((a, b) => a - b), element_count: S.els.length,
    scene_text_count: S.els.filter(e => e.text !== undefined || e.m.some(m => m.type === 'note')).length, camera_min_speed_px_s: +mn.toFixed(2), camera_still_samples: still,
    simultaneous_entrances_max: ats.reduce((m, a) => Math.max(m, ats.filter(b => Math.abs(b - a) < 1 / 24).length), 0),
    tracking_transitions: S.trans.map(t => ({ t: t.t, dur: t.dur, why: t.why })), sfx_events: S.sfx.map(s => ({ ...s, t: +s.t.toFixed(3) })).sort((a, b) => a.t - b.t) };
}
