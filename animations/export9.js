// Data for episode 9 (propeller thrust), from the live engine.
const S = require(require('path').join(__dirname, '..', 'sim', 'engine.js'));
const p = Object.assign({}, S.DEFAULTS), c = S.prepare(p), r = S.evaluate(p);
const out = { Dp: p.Dp, gear: p.gear, wake: p.wake, thrDed: p.thrDed, etaD: p.etaD, rho: c.rho, cOpt: c.cOpt, Psus: p.Psus, Ppeak: p.Ppeak };
// cruise operating point: momentum theory (actuator disk)
const op = r.opSus, v = r.vSus, Va = v * (1 - p.wake), Tg = op.T / (1 - p.thrDed);
out.cruise = { v, Va, Tnet: op.T, Tgross: Tg, Pshaft: op.Pshaft, Ppilot: op.Ppilot, eta0: op.eta0, J: op.J, cad: op.cr * 60, rpm: op.n * 60 };
out.ideal = []; for (let D = 0.15; D <= 0.5001; D += 0.01) { const A = Math.PI * D * D / 4, CT = Tg / (0.5 * c.rho * Va * Va * A); out.ideal.push([+D.toFixed(2), 2 / (1 + Math.sqrt(1 + CT)), CT]); }
{ const A = Math.PI * p.Dp ** 2 / 4, CT = Tg / (0.5 * c.rho * Va * Va * A); out.cruise.CT = CT; out.cruise.etaIdeal = 2 / (1 + Math.sqrt(1 + CT)); out.cruise.A = A; }
// bollard (standing still, peak power)
const o0 = S.operate(c, p.Ppeak, 0), A = Math.PI * p.Dp ** 2 / 4, Tg0 = o0.T / (1 - p.thrDed), Pid = Tg0 ** 1.5 / Math.sqrt(2 * c.rho * A);
out.boll = { Tnet: o0.T, Tgross: Tg0, Pshaft: o0.Pshaft, Pideal: Pid, FM: Pid / o0.Pshaft, cad: o0.cr * 60, rpm: o0.n * 60 };
// cadence match: pilot power through the drivetrain vs what the propeller absorbs
const curve = (Pm, vv) => { const pts = []; for (let cr60 = 0; cr60 <= 120; cr60 += 2) { const cr = cr60 / 60, x = cr / (2 * c.cOpt), pil = x <= 0 || x >= 1 ? 0 : p.etaD * Pm * 4 * x * (1 - x); const n = cr * p.gear, pr = S.propAt(c, n, vv); pts.push([cr60, pil, 2 * Math.PI * n * pr.Q]); } return pts; };
out.match = { cruise: curve(p.Psus, v), boll: curve(p.Ppeak, 0) };
// gearing sweep
out.gears = [6, 8, 10, 12].map(g => { const pp = Object.assign({}, p, { gear: g }), rr = S.evaluate(pp); return { gear: g, cad: rr.opSus.cr * 60, v: rr.vSus, spr: rr.sprint.time, boll: rr.bollard.peak.T }; });
require('fs').writeFileSync(require('path').join(__dirname, 'data9.json'), JSON.stringify(out));
console.log(JSON.stringify(out, (k, vv) => (k === 'ideal' || k === 'match') ? undefined : typeof vv === 'number' ? +vv.toFixed(3) : vv));
