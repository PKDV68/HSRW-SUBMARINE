// Data for the parts added with the eight-episode series: rotation inertia, blade lift, hydroplane moments, lift on the hull.
const path = require('path'), S = require(path.join(__dirname, '..', 'sim', 'engine.js'));
const p = Object.assign({}, S.DEFAULTS), c = S.prepare(p), r = S.evaluate(p);
const led = require('./ledger6.json').ledger, G = 9.81, d2r = Math.PI / 180, out = {};
const M = c.rho * c.Venv, a = p.L / 2, b = c.Deq / 2;

// ---- episode 2: added inertia of a spheroid that rotates end over end (the third curve, k')
const kRot = ba => { const e2 = 1 - ba * ba, e = Math.sqrt(e2), lg = Math.log((1 + e) / (1 - e));
  const A0 = 2 * (1 - e2) / e ** 3 * (0.5 * lg - e), B0 = 1 / e2 - (1 - e2) / (2 * e ** 3) * lg;
  return e2 * e2 * (B0 - A0) / ((2 - e2) * (2 * e2 - (2 - e2) * (B0 - A0))); };
const I0 = M / 5 * (a * a + b * b), kr = kRot(b / a), Ib = (p.mDry + c.mInt) / 5 * (a * a + b * b);
const curve = []; for (let x = 0.04; x <= 0.981; x += 0.02) curve.push([+x.toFixed(2), kRot(x)]);
// yaw moment of both rudders at full deflection, cruise speed (same as episode 5)
const u = r.vSus, q = 0.5 * c.rho * u * u, AR = 2 * p.finSpan / p.finChord, slope = A => 2 * Math.PI * A / (2 + Math.sqrt(A * A + 4)), sl = slope(AR);
const xr = 0.45 * p.L, N = q * p.nRud * c.Sfin * Math.min(p.finClMax, sl * p.finDelta * d2r) * xr;
const t10 = I => Math.sqrt(2 * 10 * d2r * I / N);
out.rot = { curve, k: kr, I0, Iw: kr * I0, Ib, N, t10: t10(Ib + kr * I0), t10dry: t10(Ib) };

// ---- episode 4: T = (u^2/2 + vtip^2/6) rho CL Sb, solved for CL with the blade area of the B3-50 series (expanded area ratio 0.50)
const Sb = 0.5 * Math.PI / 4 * p.Dp ** 2;
const blade = (T, n, Va) => { const vt = Math.PI * n * p.Dp, x = Va * Va / 2, y = vt * vt / 6; return { T, n, Va, vtip: vt, half: x, sixth: y, share: y / (x + y), CLS: T / (c.rho * (x + y)), CL: T / (c.rho * (x + y) * Sb) }; };
const D9 = require('./data9.json');
out.blade = { Sb, D: p.Dp, cruise: blade(D9.cruise.Tgross, D9.cruise.rpm / 60, D9.cruise.Va), boll: blade(D9.boll.Tgross, D9.boll.rpm / 60, 0) };

// ---- episode 6: the hydroplanes sit at the tail, so they tilt the sub; weight and buoyancy pull it level again
const BG = led.bg_full / 1000, K = p.mDry * G * BG, F1 = q * 2 * c.Sfin * sl * d2r;   // K: righting moment at 90 deg; F1: plane lift per degree at cruise
const pitch = (d, v) => { const s = F1 * (v / u) ** 2 * d * xr / K; return s >= 1 ? 90 : Math.asin(s) / d2r; };
out.plane = { u, xp: xr, F1, M1: F1 * xr, K, BG, m: p.mDry, dMax: K / (F1 * xr), dStall: p.finClMax / sl / d2r,
  pitch1: pitch(1, u), curves: [2, 5, 10].map(d => { const pts = []; for (let v = 0; v <= 2.0001; v += 0.02) { const t = pitch(d, v); pts.push([+v.toFixed(2), t]); if (t >= 90) break; } return { d, pts, at05: pitch(d, 0.5), uMax: u * Math.sqrt(K / (F1 * d * xr)) }; }),
  arm: 0.5, tilt: Math.atan(0.5 / (p.mDry * BG)) / d2r, Mkg: G * 0.5 };
out.plane.hold = out.plane.Mkg / out.plane.M1; out.plane.holdSlow = out.plane.hold * (u / 0.6) ** 2; out.plane.stray = out.plane.hold * F1;

// ---- episode 7: lift on the bare hull. NACA RM A51C14 (Hopkins 1951): the ideal cross-flow holds from the nose to x0 = 0.378 L + 0.527 x1,
// x1 = where the section shrinks fastest (the tail tip of an ellipsoid). Ideal flow: dL/dx = 2 q (k2-k1) dS/dx alpha.
const kd = c.k2 - c.k1, S0max = Math.PI * b * b, x0 = 0.378 + 0.527, xi0 = 2 * x0 - 1;
const Sx = z => S0max * (1 - z * z), Lh = 2 * q * kd * Sx(xi0);                       // N per rad
const intS = a * S0max * ((xi0 - xi0 ** 3 / 3) + 2 / 3);
const Mreal = 2 * q * kd * (intS - Sx(xi0) * xi0 * a), munk = 2 * q * kd * c.Venv;    // N m per rad, about the middle
const finL = q * 2 * c.Sfin * sl, finM = finL * xr, side = Math.PI / 4 * p.L * p.W;
const D7 = require('./data7.json').ell.k;                                            // along, edge-on, flat-on
const yaw = 2 * q * c.Venv * (D7[1] - D7[0]), pit = 2 * q * c.Venv * (D7[2] - D7[0]);
// fin span at which the fins cancel the hull (chord unchanged)
let lo = p.finSpan, hi = 2; const mom = s => q * 2 * s * p.finChord * slope(2 * s / p.finChord) * xr;
for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; if (mom(m) < Mreal) lo = m; else hi = m; }
out.lift = { x0, Lh, Lhdeg: Lh * d2r, L10: Lh * 10 * d2r, CLa: Lh / (q * side), side, finL, finLdeg: finL * d2r, finA: 2 * c.Sfin, areaRatio: side / (2 * c.Sfin),
  munk, Mreal, keep: Mreal / munk, finM, ideal: munk / finM, real: Mreal / finM, yaw, pitch: pit, flatRatio: pit / yaw, span: p.finSpan, spanNeutral: lo, ba: b / a, W: p.W, H: p.H };

// ---- episode 1: one kilogram too heavy, how fast it sinks (moving flat-on: the vertical added mass of the real 50 x 67 cm section)
const mz = p.mDry + c.mInt + D7[2] * M;
out.sink = { m: mz, a: G / mz, z10: 0.5 * G / mz * 100 };
require('fs').writeFileSync(path.join(__dirname, 'data12.json'), JSON.stringify(out));
console.log(JSON.stringify(out, (k, v) => k === 'curve' || k === 'pts' ? undefined : typeof v === 'number' ? +v.toPrecision(4) : v, 1));
