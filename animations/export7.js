// Data for episode 7 (added mass), from the live engine.
const S = require(require('path').join(__dirname, '..', 'sim', 'engine.js'));
const p = Object.assign({}, S.DEFAULTS), c = S.prepare(p), r = S.evaluate(p);
const out = { rho: c.rho, Venv: c.Venv, Deq: c.Deq, L: p.L, mDry: p.mDry, mInt: c.mInt, mA1: c.mA1, mA2: c.mA2, mLong: c.mLong, mLat: c.mLat, k1: c.k1, k2: c.k2, Rmin: c.Rmin, entrain: p.entrain };
out.ba = c.Deq / p.L;                                   // b/a of the hull (a = L/2, b = Deq/2)
// Lamb coefficients against b/a (same formula as the engine)
out.lamb = []; for (let ba = 0.04; ba <= 0.981; ba += 0.02) { const s = S.spheroid(2, 2 * ba); out.lamb.push([+ba.toFixed(2), s.k1, s.k2]); }
// 50 m time for different longitudinal masses (same run as the simulator)
const t50 = m => S.run(Object.assign({}, c, { mLong: m }), p.accDist, 'stand', null, 0.1).time;
out.t50 = { full: t50(c.mLong), noAdded: t50(c.mLong - c.mA1), noFlood: t50(p.mDry + c.mA1), dry: t50(p.mDry) };
// in a turn the momentum along the hull changes direction: the forward mass counts, not the sideways one
out.mTurn = c.mTurn; out.uSus = r.vSus; out.RminWrong = c.Rmin * c.mLat / c.mTurn;   // RminWrong: what the sideways mass would give
// the real cross-section is an ellipse, not a circle: Lamb's integrals for an ellipsoid with the hull's own L, W, H
const lam = (q, a, b, cc) => { let s = 0; const N = 40000;   // integral 0..inf of ds / ((q^2+s) sqrt((a^2+s)(b^2+s)(c^2+s))), with s = (t/(1-t))^2
  for (let i = 0; i < N; i++) { const t = (i + 0.5) / N, x = t / (1 - t), ss = x * x, ds = 2 * x / (1 - t) ** 2 / N;
    s += ds / ((q * q + ss) * Math.sqrt((a * a + ss) * (b * b + ss) * (cc * cc + ss))); } return a * b * cc * s; };
const kOf = al => al / (2 - al), ax = [p.L / 2, p.W / 2, p.H / 2];
out.W = p.W; out.H = p.H; out.ell = { k: ax.map(q => kOf(lam(q, ...ax))) }; out.ell.m = out.ell.k.map(k => k * c.rho * c.Venv);   // along L, W, H
// how much of the flood water really moves along (entrain f)
out.f = [0.5, 0.7, 0.9, 1.0].map(f => { const pp = Object.assign({}, p, { entrain: f }); const cc = S.prepare(pp); return { f, mLong: cc.mLong, mLat: cc.mLat, t50: S.evaluate(pp).acc.time, Rmin: cc.Rmin }; });
require('fs').writeFileSync(require('path').join(__dirname, 'data7.json'), JSON.stringify(out));
console.log(JSON.stringify(out, (k, v) => k === 'lamb' ? undefined : typeof v === 'number' ? +v.toFixed(3) : v));
