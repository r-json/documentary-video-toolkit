// Example: two sets in one world. A paper-cut hill, then a tracking move into a room with an evidence wall.
// Shows all six layer jobs, words fixed to surfaces, word-by-word timing, rip/peel/drop and one motivated track.
window.SCENE = (S, { add, camera, track, noise, poly }) => {
  S.dur = 9; const L = S.look, RX = 4600;                      // set B sits 4600 px to the right
  const ridge = (id, w, h, amp, f = 2.2) => { const q = []; for (let i = 0; i <= 90; i++) { const u = i / 90; q.push([u * w, 380 - amp * (Math.exp(-(((u - .52) / .2) ** 2)) + .35 * noise(id, u * f * 3)) + noise(id + 'e', i * 1.2) * 9]) } return q };
  const hill = (id, o, col, amp) => { const w = 4200, h = 1300, q = ridge(id, w, h, amp), cut = d => poly([...q.map(p => [p[0], p[1] + d + (d ? noise(id + 'c', p[0] * .03) * 9 : 0)]), [w, h], [0, h]], w, h);
    return add({ id, w, h, shadow: 1.5, ...o, html: `<div class=fill style="background:#FBF8F1;clip-path:${cut(0)}"></div><div class=fill style="background:${col};clip-path:${cut(11)}"><div class=fill style="background:url(/tex/paper_3.jpg);mix-blend-mode:multiply;opacity:.75"></div></div>` }) };
  // --- set A: the hill
  add({ id: 'sun', layer: 1, x: 420, y: -330, z: -900, w: 520, h: 520, fill: L.accent, clip: 'circle(47%)', shadow: 1.2, enter: { at: .15, how: 'drop', dur: .6 } });
  hill('far', { layer: 1, x: 0, y: 570, z: -620 }, L.tones[0], 300);
  add({ id: 'title', layer: 3, x: -40, y: -90, z: -430, w: 1500, h: 420, text: 'NEW GROUND', size: 300, font: 'EdCond', track: 4, color: L.ink, wordsAt: [.9, 1.35], wordSfx: 'card_thud', shadow: .7 });
  hill('mid', { layer: 2, x: -120, y: 690, z: -200, enter: { at: .45, how: 'slide', from: 90, dist: 700, dur: .7 } }, L.tones[1], 260);
  add({ id: 'strip', layer: 3, x: -330, y: 245, z: 60, rz: -2.4, w: 900, h: 128, torn: 9, text: 'this beach was a hill', size: 84, font: 'EdSerif', enter: { at: 2.0, how: 'rip', dur: .55 }, shadow: .8,
    marks: [{ type: 'circle', x: 588, y: 4, w: 190, h: 118, at: 2.9, dur: .6 }] });
  add({ id: 'surf', layer: 2, x: 250, y: 620, z: 110, w: 2600, h: 420, torn: 26, sides: 't', fill: L.tones[2], enter: { at: 1.7, how: 'slide', from: 0, dist: 1500, dur: .8 } });
  add({ id: 'fgL', layer: 4, x: -900, y: 470, z: 560, rz: 9, w: 760, h: 520, torn: 30, fill: L.deep, shadow: 1.6 });
  add({ id: 'fgR', layer: 4, x: 800, y: -430, z: 600, rz: 14, w: 640, h: 260, torn: 24, fill: L.card, shadow: 1.6 });
  // --- set B: a room. Floor and walls are real planes the camera moves through.
  add({ id: 'wall', layer: 1, x: RX, y: -260, z: -1100, w: 4200, h: 1900, fill: L.tones[3], paper: 1, shadow: 0 });
  add({ id: 'side', layer: 1, x: RX - 1500, y: -260, z: -300, ry: 78, w: 2200, h: 1900, fill: L.tones[4], paper: 1, shadow: 0 });
  add({ id: 'table', layer: 1, x: RX, y: 350, z: -250, rx: 84, w: 3400, h: 1900, fill: L.tones[5], paper: 1, shadow: 0 });
  add({ id: 'wallword', layer: 3, x: RX + 600, y: -560, z: -1090, w: 1500, h: 330, text: 'the evidence', size: 250, font: 'EdItalic', color: L.deep });
  add({ id: 'sheet', layer: 2, x: RX - 330, y: -170, z: -640, ry: 9, rz: -1.5, w: 760, h: 960, torn: 12, enter: { at: 4.75, how: 'peel', dur: .6 },
    html: `<div style="position:absolute;left:70px;top:80px;font:64px/1.05 EdSerif;color:${L.ink}">Sixty years ago,<br>the ground under<br>this beach<br>was a hill.</div><div style="position:absolute;left:70px;top:440px;width:600px;height:2px;background:${L.ink}"></div><div style="position:absolute;left:70px;top:470px;font:22px EdMono;color:${L.ink}">NARRATION, COLD OPEN</div>`,
    marks: [{ type: 'highlight', x: 64, y: 292, w: 310, h: 62, at: 6.0, dur: .5 }, { type: 'note', x: 120, y: 590, w: 560, size: 104, text: 'so where\ndid it go?', at: 6.7, dur: .7 }] });
  add({ id: 'card2', layer: 2, x: RX + 420, y: -20, z: -480, ry: -13, rz: 2.5, w: 620, h: 420, torn: 11, fill: L.accent, text: 'cut\ndown', size: 200, font: 'EdCond', color: L.n === 1 || L.n === 5 ? L.ink : '#FBF8F1', lead: .82, enter: { at: 5.6, how: 'drop', dur: .55 } });
  add({ id: 'tableword', layer: 3, x: RX + 60, y: 309, z: -578, rx: 84, w: 1500, h: 260, text: 'poured into the water', size: 150, font: 'EdSerif', color: L.card, wordsAt: [6.2, 6.4, 6.6, 6.8] });
  add({ id: 'fgB', layer: 4, x: RX + 860, y: 300, z: 520, rz: -12, w: 420, h: 900, torn: 28, fill: L.deep, shadow: 1.6 });
  camera([0, { x: -90, y: 40, z: 1900, ry: -3 }], [4.0, { x: 70, y: -30, z: 1430, ry: 2.5, rx: 1.5 }], [4.9, { x: RX - 160, y: -40, z: 1350, ry: -5, rx: 0 }, x => x < .5 ? 8 * x ** 4 : 1 - Math.pow(-2 * x + 2, 4) / 2], [9, { x: RX + 110, y: -70, z: 960, ry: 4, rx: -4 }]);
  track(4.45, .9, { why: 'the story moves from the place to the proof' });
};
