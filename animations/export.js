// Dump the numbers and curves the animations need, straight from the live simulator engine.
const S = require(require('path').join(__dirname, '..', 'sim', 'engine.js'));
const p = Object.assign({}, S.DEFAULTS), c = S.prepare(p), r = S.evaluate(p);
const out = { p, c: {}, r: {} };
for (const k of ['rho', 'nu', 'Deq', 'Sw', 'Venv', 'Af', 'ffHull', 'mInt', 'mA1', 'mA2', 'mLong', 'mLat', 'mTurn', 'k1', 'k2', 'Rmin', 'CLr', 'J0T', 'J0Q', 'KT0', 'KQ0']) out.c[k] = c[k];
out.r = {
  vSus: r.vSus, vPeak: r.vPeak, op: r.opSus, drag: r.dSus, boll: r.bollard.peak.T, bollSus: r.bollard.sus.T,
  acc: r.acc.time, accV: r.acc.vEnd, spr: r.sprint.time, sprAvg: r.sprint.avg,
  sl: r.slalom.run.time, slLen: r.slalom.len, Rreq: r.slalom.Rreq, A: r.slalom.A, Ause: r.slalom.Ause, clear: r.slalom.clear,
  air: r.air, effPE: r.effPE
};
// slalom if the hull adds nothing to the rudders (turning gain 1 instead of the guessed 2)
{ const p1 = Object.assign({}, p, { turnGain: 1 }), c1 = S.prepare(p1), s1 = S.slalomPath(c1); out.g1 = { Rmin: c1.Rmin, Ause: s1.Ause, clear: s1.clear }; }
out.curves = S.curves(p, 60);
out.accTrace = r.acc.trace.map(q => [q[0], q[1], q[2], q[3]]);
out.sprTrace = r.sprint.trace.map(q => [q[0], q[1], q[2], q[3]]);
// friction line, Re from 1e5 to 1e8
out.cf = []; for (let e = 5; e <= 8.001; e += 0.05) { const Re = 10 ** e; out.cf.push([e, 0.075 / (Math.log10(Re) - 2) ** 2]); }
out.ReSus = r.vSus * p.L / c.nu;
// propeller curves
out.prop = []; for (let J = 0; J <= 1.2; J += 0.02) { const KT = c.KT0 * (1 - J / c.J0T), KQ = c.KQ0 * (1 - J / c.J0Q); out.prop.push([J, KT, 10 * KQ, KT > 0 && KQ > 0 ? J * KT / (2 * Math.PI * KQ) : null]); }
// pilot fade and cadence curve
out.fade = []; for (let t = 0; t <= 60; t += 0.5) out.fade.push([t, p.Psus + (p.Ppeak - p.Psus) * Math.exp(-t / p.tau)]);
out.cad = []; for (let cr = 0; cr <= 120; cr += 2) { const x = cr / 120; out.cad.push([cr, 4 * x * (1 - x)]); }
require('fs').writeFileSync(require('path').join(__dirname, 'data.json'), JSON.stringify(out));
console.log(JSON.stringify({ vSus: r.vSus, boll: r.bollard.peak.T, acc: r.acc.time, spr: r.sprint.time, sl: r.slalom.run.time, mLong: c.mLong, Rmin: c.Rmin, Rreq: r.slalom.Rreq, J: r.opSus.J, eta: r.opSus.eta0, ReSus: out.ReSus, cad: r.opSus.cr * 60, drag: r.dSus }, (k, v) => typeof v === 'number' ? +v.toFixed(3) : v));
