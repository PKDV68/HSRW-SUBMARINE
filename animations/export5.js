// Data for episode 5 (steering and depth), from the live engine.
const S = require(require('path').join(__dirname, '..', 'sim', 'engine.js'));
const p = Object.assign({}, S.DEFAULTS);
const c = S.prepare(p), r = S.evaluate(p);
const d2r = Math.PI / 180;

const ARe = 2 * p.finSpan / p.finChord;                          // hull acts as an endplate
const a = 2 * Math.PI * ARe / (2 + Math.sqrt(ARe * ARe + 4));    // Helmbold lift slope, per rad
const dStall = p.finClMax / a / d2r;                             // deg
const u = r.vSus;                                                // cruise speed, m/s
const q = 0.5 * c.rho * u * u;
const nPlane = 2;                                                // fins per plane (2 rudders, 2 hydroplanes)

// 1. rudder: lift, yaw moment, turn radius (speed cancels)
const xr = 0.45 * p.L;                                           // fin lever from the centre of gravity, m
const CLr = Math.min(p.finClMax, a * p.finDelta * d2r);
const Lr = q * nPlane * c.Sfin * CLr;

// 2. hydroplanes: deflection to carry a weight error, vs speed
const planes = [0.5, 1, 2].map(kg => ({ kg, pts: [] }));
for (let v = 0.3; v <= 2.0001; v += 0.05) {
  const qq = 0.5 * c.rho * v * v;
  for (const pl of planes) pl.pts.push([+v.toFixed(2), +(pl.kg * 9.81 / (qq * nPlane * c.Sfin * a) / d2r).toFixed(2)]);
}
const kg1 = 9.81 / (q * nPlane * c.Sfin * a) / d2r;              // deg at cruise for 1 kg
const vMin1 = Math.sqrt(2 * 9.81 / (c.rho * nPlane * c.Sfin * p.finClMax)); // slowest speed that still carries 1 kg

// 3. hull: Munk moment (added-mass coupling) against the fin restoring moment, per rad of angle of attack
const kDiff = c.mA2 / (c.rho * c.Venv) - c.mA1 / (c.rho * c.Venv);   // k2 - k1
const munk = q * 2 * c.Venv * kDiff;                              // N m per rad (small angles)
const finM = q * nPlane * c.Sfin * a * xr;                        // N m per rad
// 4. coupling: heeled sub, rudder force partly vertical. Only the rudders tilt their force with the hull, so use the rudder lift
// at full deflection (Lr), not the side force on the whole sub in a turn (Fturn).
const sl = r.slalom;
const Fturn = c.mTurn * u * u / sl.Rreq;
const Qc = r.opSus.Pshaft / (2 * Math.PI * r.opSus.n);
const heel = bg => { const s = Qc / (p.mDry * 9.81 * bg); return s >= 1 ? 90 : Math.asin(s) / d2r; };
const BG = require('./ledger6.json').ledger.bg_full / 1000;      // trim ledger, m
const phiOld = heel(0.005), phi = heel(BG), phiFix = heel(0.033);

const out = {
  rho: c.rho, u, q, Sfin: c.Sfin, span: p.finSpan, chord: p.finChord, ARe, a, dStall, ClMax: p.finClMax, delta: p.finDelta,
  L: p.L, xr, CLr, Lr, Nr: Lr * xr, mLat: c.mLat, mTurn: c.mTurn, gain: p.turnGain, Rmin1: 2 * c.mTurn / (c.rho * p.nRud * c.Sfin * CLr), Rmin: c.Rmin, Rreq: sl.Rreq,
  planes, kg1, vMin1,
  k1: c.mA1 / (c.rho * c.Venv), k2: c.mA2 / (c.rho * c.Venv), kDiff, Venv: c.Venv, munk, finM,
  Fturn, BG, phiOld, phi, phiFix, FvOld: Lr * Math.sin(phiOld * d2r), Fv: Lr * Math.sin(phi * d2r), FvFix: Lr * Math.sin(phiFix * d2r)
};
console.log(JSON.stringify(Object.fromEntries(Object.entries(out).filter(([k]) => k !== 'planes').map(([k, v]) => [k, typeof v === 'number' ? +v.toPrecision(4) : v]))));
require('fs').writeFileSync(require('path').join(__dirname, 'data5.json'), JSON.stringify(out));
