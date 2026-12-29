/* ISURUS performance simulator: physics engine.
   Plain JS, no dependencies. Used by /sim/index.html and testable in Node (module.exports at the bottom).
   All internal units SI: m, kg, s, N, W, rad. */
(function (root) {
'use strict';

/* ---------- defaults (ISURUS, Dec 2026) ---------- */
const DEFAULTS = {
  // water
  T: 15,              // °C, Haslar ship tank
  depth: 3,           // m, running depth (air use only)
  // hull
  L: 2.60,            // m, hull length nose tip to tail
  W: 0.50,            // m, max width
  H: 0.67,            // m, max height (check against CAD)
  autoGeom: true,     // estimate wetted area and envelope volume from L, W, H
  Sw: 3.6,            // m², wetted area if not automatic (CAD shells hull + hatch + nose)
  Venv: 0.46,         // m³, volume inside the hull skin if not automatic
  mDry: 122,          // kg, sub + pilot + air, out of water
  entrain: 0.9,       // fraction of internal flood water carried along
  dCd: 0.10,          // flooded-hull + excrescence allowance, Cd on frontal area (calibrate!)
  holes: 2, holeD: 0.15, holeCd: 0.10,   // free-flood holes (count, Ø m, Cd on hole area)
  tailHub: 'tophat',  // 'tophat' | 'cone' | 'none'
  // fins
  nFin: 4, nRud: 2,   // total fins, of which vertical (rudders)
  finSpan: 0.15, finChord: 0.20, finTc: 0.12,
  finClMax: 0.9, finDelta: 20, turnGain: 2.0, Rmeas: 0, // Rmeas > 0 overrides the turning model
  tailSpan: 0.83,     // m, overall span across the fins (induced drag in turns)
  // propeller (generic 3-blade B-series fit)
  Dp: 0.30, PD: 1.0, gear: 8, etaD: 0.90, wake: 0.10, thrDed: 0.10, propQ: 0.90,
  // pilot
  Ppeak: 350, Psus: 180, tau: 12, cad: 60,
  rmvRest: 15, rmvK: 0.12, // L/min at surface: rest + per watt
  cylL: 3, pFill: 200, pRes: 50, waitMin: 3,
  // events
  accDist: 50, sprintDist: 200, runUp: 20,
  slalomLen: 150, poles: 12, poleGap: 12, poleClear: 0.5
};

/* ---------- water ---------- */
function rhoWater(T) { // fresh water, Tanaka et al. (2001)
  return 999.974950 * (1 - (T - 3.983035) ** 2 * (T + 301.797) / (522528.9 * (T + 69.34881)));
}
function nuWater(T) { // kinematic viscosity, Vogel-type fit
  const mu = 2.414e-5 * Math.pow(10, 247.8 / (T + 273.15 - 140));
  return mu / rhoWater(T);
}

/* ---------- geometry ---------- */
function spheroid(L, D) {
  const a = L / 2, b = D / 2, e = Math.sqrt(1 - (b / a) ** 2);
  const Sw = 2 * Math.PI * b * b * (1 + a / (b * e) * Math.asin(e));
  const V = Math.PI / 6 * L * D * D;
  // Lamb's added-mass coefficients for a prolate spheroid
  const a0 = 2 * (1 - e * e) / e ** 3 * (0.5 * Math.log((1 + e) / (1 - e)) - e);
  const b0 = 1 / (e * e) - (1 - e * e) / (2 * e ** 3) * Math.log((1 + e) / (1 - e));
  return { Sw, V, k1: a0 / (2 - a0), k2: b0 / (2 - b0) };
}

/* ---------- derived constants for one configuration ---------- */
function prepare(p) {
  const rho = rhoWater(p.T), nu = nuWater(p.T);
  const Deq = Math.sqrt(p.W * p.H), sph = spheroid(p.L, Deq);
  const Sw = p.autoGeom ? sph.Sw : p.Sw, Venv = p.autoGeom ? sph.V : p.Venv;
  const Af = Math.PI / 4 * p.W * p.H;
  const dl = Deq / p.L, ffHull = 1 + 1.5 * dl ** 1.5 + 7 * dl ** 3; // Hoerner, bodies of revolution
  const Sfin = p.finSpan * p.finChord, ffFin = 1 + 2 * p.finTc + 60 * p.finTc ** 4;
  const Ahole = Math.PI / 4 * p.holeD ** 2;
  const hubCdA = p.tailHub === 'tophat' ? 0.0045 : p.tailHub === 'cone' ? 0.0006 : 0.0015;
  // masses
  const mInt = Math.max(0, rho * Venv - p.mDry) * p.entrain;      // neutral sub: solids displace mDry
  const mA1 = sph.k1 * rho * Venv, mA2 = sph.k2 * rho * Venv;
  const mLong = p.mDry + mInt + mA1, mLat = p.mDry + mInt + mA2;
  // Mass that has to be turned. In a turn the sub still moves almost nose-first, so the momentum that changes direction is
  // mLong*u: Kirchhoff's equations give the side force (m + m11)*u*r, with the SURGE added mass. The sway mass mLat only
  // counts when the sub is accelerated sideways. (Until Dec 2026 this used mLat, which made the turn 1.8 times too wide.)
  const mTurn = mLong;
  // turning: rudder lift with hull as endplate; turnGain = side force on the whole sub / rudder lift (a guess, measure it)
  const ARe = 2 * p.finSpan / p.finChord;
  const cla = 2 * Math.PI * ARe / (2 + Math.sqrt(ARe * ARe + 4)); // Helmbold, per rad
  const CLr = Math.min(p.finClMax, cla * p.finDelta * Math.PI / 180);
  const Rmin = p.Rmeas > 0 ? p.Rmeas : 2 * mTurn / (rho * p.turnGain * p.nRud * Sfin * CLr);
  // propeller fit (B3-50 style, linear in J)
  const J0T = 0.12 + 0.94 * p.PD, J0Q = 1.12 * J0T;
  const KT0 = 0.42 * Math.pow(p.PD, 1.2) * p.propQ, KQ0 = 0.052 * Math.pow(p.PD, 1.8);
  return { p, rho, nu, Deq, Sw, Venv, Af, ffHull, Sfin, ffFin, Ahole, hubCdA, mInt, mA1, mA2, mLong, mLat, mTurn,
    k1: sph.k1, k2: sph.k2, ARe, cla, CLr, Rmin, J0T, J0Q, KT0, KQ0, cOpt: p.cad / 60 };
}

/* ---------- resistance ---------- */
const cfITTC = Re => 0.075 / (Math.log10(Math.max(Re, 1e4)) - 2) ** 2;
function drag(c, v, kappa) { // kappa: path curvature 1/m (slalom); returns components in N
  const { p, rho, nu } = c, q = 0.5 * rho * v * v;
  const hull = q * c.Sw * cfITTC(v * p.L / nu) * c.ffHull;
  const fins = q * 2 * c.Sfin * p.nFin * cfITTC(v * p.finChord / nu) * c.ffFin;
  const holes = q * p.holes * c.Ahole * p.holeCd;
  const hub = q * c.hubCdA;
  const allow = q * c.Af * p.dCd;
  let turn = 0;
  if (kappa && v > 0.01) { const F = c.mTurn * v * v * kappa; turn = F * F / (q * Math.PI * p.tailSpan ** 2); }
  return { hull, fins, holes, hub, allow, turn, total: hull + fins + holes + hub + allow + turn };
}

/* ---------- pilot + propeller operating point ---------- */
function pilotMax(c, t) { const p = c.p; return p.Psus + (p.Ppeak - p.Psus) * Math.exp(-t / p.tau); }
// power the pilot can give at crank rate cr (rev/s) when fresh enough to give Pm at optimum cadence
const pilotAt = (c, Pm, cr) => { const x = cr / (2 * c.cOpt); return x <= 0 || x >= 1 ? 0 : Pm * 4 * x * (1 - x); };
function propAt(c, n, v) { // n prop rev/s, v sub speed
  const { p, rho } = c, Va = v * (1 - p.wake), J = n > 1e-6 ? Va / (n * p.Dp) : 99;
  const KT = c.KT0 * (1 - J / c.J0T), KQ = c.KQ0 * (1 - J / c.J0Q);
  return { J, T: KT * rho * n * n * p.Dp ** 4, Q: KQ * rho * n * n * p.Dp ** 5, eta0: KQ > 0 && KT > 0 ? J * KT / (2 * Math.PI * KQ) : 0 };
}
// solve crank rate where the pilot's power (through the drivetrain) equals what the prop absorbs
function operate(c, Pm, v) {
  const p = c.p, cmax = 2 * c.cOpt;
  const f = cr => { const n = cr * p.gear, pr = propAt(c, n, v); return p.etaD * pilotAt(c, Pm, cr) - 2 * Math.PI * n * pr.Q; };
  let hi = cmax * 0.999, lo = null;
  // walk down from max cadence to find the bracket (f<0 above, f>0 below)
  const N = 24;
  for (let i = N - 1; i >= 1; i--) { const cr = cmax * i / N; if (f(cr) > 0) { lo = cr; hi = cmax * (i + 1) / N; break; } }
  if (lo === null) return { cr: 0, n: 0, T: 0, Ppilot: 0, Pshaft: 0, J: 0, eta0: 0 };
  for (let k = 0; k < 24; k++) { const m = (lo + hi) / 2; if (f(m) > 0) lo = m; else hi = m; }
  const cr = lo, n = cr * p.gear, pr = propAt(c, n, v);
  return { cr, n, T: Math.max(0, pr.T * (1 - p.thrDed)), Ppilot: pilotAt(c, Pm, cr), Pshaft: 2 * Math.PI * n * pr.Q, J: pr.J, eta0: pr.eta0 };
}

/* steady top speed at a given pilot power level */
function steady(c, Pm, kappa) {
  let lo = 0, hi = 6;
  for (let k = 0; k < 30; k++) { const v = (lo + hi) / 2; if (operate(c, Pm, v).T > drag(c, v, kappa).total) lo = v; else hi = v; }
  return lo;
}

/* ---------- time-domain run along a path ----------
   dist: path length to time; start: 'stand' | 'fly' (fly = run-up before the timed line);
   kappaAt(s): curvature at path position s (from the timed start line) */
function run(c, dist, start, kappaAt, dt) {
  dt = dt || 0.1;
  const p = c.p, k = kappaAt || (() => 0);
  let s = start === 'fly' ? -p.runUp : 0, v = 0, t = 0, tStart = start === 'fly' ? null : 0;
  const tr = []; let Emech = 0;
  const acc = (tt, ss, vv) => (operate(c, pilotMax(c, tt), vv).T - drag(c, vv, k(ss)).total) / c.mLong;
  let guard = 0;
  while (s < dist && guard++ < 200000) {
    const a1 = acc(t, s, v), v1 = v + a1 * dt / 2;
    const a2 = acc(t + dt / 2, s + v * dt / 2, v1), v2 = v + a2 * dt / 2;
    const a3 = acc(t + dt / 2, s + v1 * dt / 2, v2), v3 = v + a3 * dt;
    const a4 = acc(t + dt, s + v2 * dt, v3);
    const ds = dt * (v + 2 * v1 + 2 * v2 + v3) / 6, dv = dt * (a1 + 2 * a2 + 2 * a3 + a4) / 6;
    const sPrev = s, vPrev = v;
    s += ds; v = Math.max(0, v + dv); t += dt;
    if (tStart === null && s >= 0) tStart = t - dt * (s / Math.max(ds, 1e-9)); // interpolate line crossing
    if (s >= dist) { const fr = (dist - sPrev) / Math.max(ds, 1e-9); t = t - dt + dt * fr; v = vPrev + (v - vPrev) * fr; s = dist; }
    if (tStart !== null && (tr.length === 0 || t - tStart - tr[tr.length - 1][0] >= 0.25 || s >= dist)) {
      const op = operate(c, pilotMax(c, t), v);
      tr.push([t - tStart, Math.max(0, s), v, op.Ppilot, op.T, op.cr * 60]);
    }
    if (t > 900) break; // stalled
  }
  const T = s >= dist ? t - tStart : Infinity;
  return { time: T, vEnd: v, trace: tr, avg: T > 0 && isFinite(T) ? dist / T : 0, tAll: t };
}

/* ---------- slalom geometry ---------- */
function slalomPath(c) {
  const p = c.p, A = p.poleClear + p.W / 2, s = p.poleGap, n = p.poles;
  const span = (n - 1) * s, lead = Math.max(0, (p.slalomLen - span) / 2);
  const x0 = lead, x1 = lead + span;
  const kAmp = A * (Math.PI / s) ** 2, Rreq = 1 / kAmp;
  // feasible amplitude given the turning limit
  const Amax = 1 / (c.Rmin * (Math.PI / s) ** 2), feasible = c.Rmin <= Rreq;
  const Ause = Math.min(A, Amax), clear = Ause - p.W / 2, contacts = clear < 0 ? p.poles : 0;
  const y = x => x < x0 - s / 2 || x > x1 + s / 2 ? 0 : Ause * Math.cos(Math.PI * (x - x0) / s);
  const yp = x => x < x0 - s / 2 || x > x1 + s / 2 ? 0 : -Ause * Math.PI / s * Math.sin(Math.PI * (x - x0) / s);
  const ypp = x => x < x0 - s / 2 || x > x1 + s / 2 ? 0 : -Ause * (Math.PI / s) ** 2 * Math.cos(Math.PI * (x - x0) / s);
  // arc-length table
  const N = 3000, xs = [0], ss = [0];
  for (let i = 1; i <= N; i++) { const x = p.slalomLen * i / N, xm = x - p.slalomLen / N / 2; xs.push(x); ss.push(ss[i - 1] + p.slalomLen / N * Math.sqrt(1 + yp(xm) ** 2)); }
  const len = ss[N];
  const xOf = sv => { if (sv <= 0) return sv; if (sv >= len) return p.slalomLen + (sv - len); let lo = 0, hi = N; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ss[m] < sv) lo = m; else hi = m; } return xs[lo] + (xs[hi] - xs[lo]) * (sv - ss[lo]) / (ss[hi] - ss[lo]); };
  const kappaAt = sv => { const x = xOf(sv); if (x < 0 || x > p.slalomLen) return 0; return Math.abs(ypp(x)) / (1 + yp(x) ** 2) ** 1.5; };
  const poles = []; for (let i = 0; i < n; i++) poles.push([x0 + i * s, 0]);
  return { A, Amax, Ause, clear, contacts, Rreq, feasible, len, kappaAt, y, xOf, poles, x0, x1 };
}

/* ---------- air ---------- */
function airUse(c, runs) { // runs: [{dur, Pavg}]
  const p = c.p, fac = 1 + p.depth / 10;
  const usable = p.cylL * (p.pFill - p.pRes); // surface litres
  const waitL = p.rmvRest * fac * p.waitMin;
  const perRun = runs.map(r => waitL + (p.rmvRest + p.rmvK * r.Pavg) * fac * r.dur / 60);
  return { usable, fac, waitL, perRun };
}

/* ---------- full evaluation ---------- */
function evaluate(params, opts) {
  opts = opts || {};
  const p = Object.assign({}, DEFAULTS, params), c = prepare(p);
  const dt = opts.fast ? 0.2 : 0.1;
  const vSus = steady(c, p.Psus), vPeak = steady(c, p.Ppeak);
  const bollPeak = operate(c, p.Ppeak, 0), bollSus = operate(c, p.Psus, 0);
  const acc = run(c, p.accDist, 'stand', null, dt);
  const spr = run(c, p.sprintDist, 'fly', null, dt);
  const sl = slalomPath(c);
  const slr = run(c, sl.len, 'fly', sl.kappaAt, dt);
  const avgP = r => r.trace.length ? r.trace.reduce((a, x) => a + x[3], 0) / r.trace.length : 0;
  const air = airUse(c, [{ dur: acc.time, Pavg: avgP(acc) }, { dur: spr.time, Pavg: avgP(spr) }, { dur: slr.time, Pavg: avgP(slr) }]);
  const opSus = operate(c, p.Psus, vSus), dSus = drag(c, vSus);
  return {
    p, c, vSus, vPeak, opSus, dSus,
    bollard: { peak: bollPeak, sus: bollSus },
    acc, sprint: spr, slalom: Object.assign(sl, { run: slr }), air,
    effPE: vSus * dSus.total / p.Psus // overall propulsive efficiency at cruise
  };
}

/* curves for charts */
function curves(params, n) {
  const p = Object.assign({}, DEFAULTS, params), c = prepare(p); n = n || 40;
  const vmax = Math.max(1, steady(c, p.Ppeak) * 1.25), out = [];
  for (let i = 0; i <= n; i++) {
    const v = vmax * i / n, d = drag(c, v);
    out.push({ v, drag: d.total, tPeak: operate(c, p.Ppeak, v).T, tSus: operate(c, p.Psus, v).T });
  }
  return out;
}

const API = { DEFAULTS, rhoWater, nuWater, spheroid, prepare, drag, operate, steady, run, slalomPath, evaluate, curves, propAt };
if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.SubSim = API;
})(this);
