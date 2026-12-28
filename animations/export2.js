// Data for episodes 2 (design decisions) and 3 (roll stability), from the live engine.
const S = require(require('path').join(__dirname, '..', 'sim', 'engine.js'));
const base = Object.assign({}, S.DEFAULTS);
const out = {};

// 1. pitch sweep at fixed gear
out.pitch = [];
for (let pd = 0.6; pd <= 1.6001; pd += 0.05) {
  const p = Object.assign({}, base, { PD: +pd.toFixed(2) });
  const r = S.evaluate(p, { fast: true });
  out.pitch.push({ pd: p.PD, curves: S.curves(p, 40).filter(q => q.v <= 2.4), boll: r.bollard.peak.T, spr: r.sprint.time, acc: r.acc.time, sl: r.slalom.run.time, v: r.vSus, cad: r.opSus.cr * 60 });
}

// 2. tail hub
out.hub = {};
for (const h of ['tophat', 'cone']) {
  const r = S.evaluate(Object.assign({}, base, { tailHub: h }));
  out.hub[h] = { drag: r.dSus, v: r.vSus, spr: r.sprint.time, acc: r.acc.time };
}

// 3. rudder span sweep (chord 0.20)
out.rud = [];
for (let sp = 0.10; sp <= 0.3001; sp += 0.01) {
  const p = Object.assign({}, base, { finSpan: +sp.toFixed(2) });
  const c = S.prepare(p), r = S.evaluate(p, { fast: true });
  const p1 = Object.assign({}, p, { turnGain: 1 }), c1 = S.prepare(p1), s1 = S.slalomPath(c1);   // hull adds nothing
  out.rud.push({ Rmin1: c1.Rmin, clear1: s1.clear, Ause1: s1.Ause, span: p.finSpan, area: p.finSpan * p.finChord, Rmin: c.Rmin, clear: r.slalom.clear, Ause: r.slalom.Ause, A: r.slalom.A, sl: r.slalom.run.time, spr: r.sprint.time, Rreq: r.slalom.Rreq });
}

// 4. roll: prop torque reacted by the hull
const r0 = S.evaluate(base);
const Q = o => o.Pshaft / (2 * Math.PI * o.n);
out.roll = { m: base.mDry, g: 9.81, Qcruise: Q(r0.opSus), Qboll: Q(r0.bollard.peak), QbollSus: Q(r0.bollard.sus), W: base.W, H: base.H };
console.log(JSON.stringify({
  pitch: out.pitch.map(q => [q.pd, +q.boll.toFixed(0), +q.spr.toFixed(1), +q.cad.toFixed(0)]),
  hub: Object.fromEntries(Object.entries(out.hub).map(([k, v]) => [k, [+v.drag.total.toFixed(1), +v.v.toFixed(3), +v.spr.toFixed(1)]])),
  rud: out.rud.filter((q, i) => i % 2 === 0).map(q => [q.span, +q.Rmin.toFixed(1), +q.clear.toFixed(2), +q.sl.toFixed(1), +q.spr.toFixed(1)]),
  roll: out.roll
}));
require('fs').writeFileSync(require('path').join(__dirname, 'data2.json'), JSON.stringify(out));
