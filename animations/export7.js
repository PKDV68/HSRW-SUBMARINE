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
// turning radius is proportional to the sideways mass
out.RminNoAdded = c.Rmin * (c.mLat - c.mA2) / c.mLat;
// how much of the flood water really moves along (entrain f)
out.f = [0.5, 0.7, 0.9, 1.0].map(f => { const pp = Object.assign({}, p, { entrain: f }); const cc = S.prepare(pp); return { f, mLong: cc.mLong, mLat: cc.mLat, t50: S.evaluate(pp).acc.time, Rmin: cc.Rmin }; });
require('fs').writeFileSync(require('path').join(__dirname, 'data7.json'), JSON.stringify(out));
console.log(JSON.stringify(out, (k, v) => k === 'lamb' ? undefined : typeof v === 'number' ? +v.toFixed(3) : v));
