// Data for episode 8 (viscous drag), from the live engine.
const S = require(require('path').join(__dirname, '..', 'sim', 'engine.js'));
const p = Object.assign({}, S.DEFAULTS), c = S.prepare(p), r = S.evaluate(p);
const out = { p: { dCd: p.dCd }, vSus: r.vSus, d: r.dSus, Ppilot: r.opSus.Ppilot, Pshaft: r.opSus.Pshaft, spr: r.sprint.time, Af: c.Af, rho: c.rho };
out.curves = []; for (let v = 0.2; v <= 2.4001; v += 0.05) { const d = S.drag(c, v, 0); out.curves.push([+v.toFixed(2), d.hull, d.allow, d.hub, d.holes + d.fins, d.total]); }
const R = v => S.drag(c, v, 0).total, v0 = r.vSus;
out.exponent = Math.log(R(1.1 * v0) / R(0.9 * v0)) / Math.log(1.1 / 0.9);          // local R ~ v^n at cruise
out.Pdrag = R(v0) * v0;                                                              // useful power, W
out.P10 = (R(1.1 * v0) * 1.1 * v0) / (R(v0) * v0);                                   // power ratio for +10 % speed
out.sweep = [0, 0.05, 0.10, 0.15, 0.20].map(dc => { const pp = Object.assign({}, p, { dCd: dc }), rr = S.evaluate(pp); return { dCd: dc, v: rr.vSus, R: rr.dSus.total, spr: rr.sprint.time }; });
const q0 = 0.5 * c.rho * v0 * v0;
const a = S.evaluate(Object.assign({}, p, { dCd: p.dCd + 0.01 }));
out.per001 = { N: q0 * c.Af * 0.01, spr: a.sprint.time - r.sprint.time };           // worth of 0.01 in delta Cd
const cone = S.evaluate(Object.assign({}, p, { tailHub: 'cone' }));
out.cone = { hubN: r.dSus.hub, hubNcone: cone.dSus.hub, sprDelta: cone.sprint.time - r.sprint.time, vCone: cone.vSus };
require('fs').writeFileSync(require('path').join(__dirname, 'data8.json'), JSON.stringify(out));
console.log(JSON.stringify(out, (k, v) => k === 'curves' ? undefined : typeof v === 'number' ? +v.toFixed(3) : v));
