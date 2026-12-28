/* Runs the simulator off the main thread so the page stays responsive. */
importScripts('engine.js');
const S = self.SubSim;

function summarize(r) {
  const sl = r.slalom, path = [];
  for (let i = 0; i <= 300; i++) { const x = r.p.slalomLen * i / 300; path.push([x, sl.y(x)]); }
  const c = r.c;
  return {
    p: r.p,
    c: { rho: c.rho, nu: c.nu, Deq: c.Deq, Sw: c.Sw, Venv: c.Venv, Af: c.Af, ffHull: c.ffHull, mInt: c.mInt, mA1: c.mA1, mA2: c.mA2,
      mLong: c.mLong, mLat: c.mLat, mTurn: c.mTurn, k1: c.k1, k2: c.k2, Rmin: c.Rmin, CLr: c.CLr, ARe: c.ARe },
    vSus: r.vSus, vPeak: r.vPeak, opSus: r.opSus, dSus: r.dSus, effPE: r.effPE,
    bollard: r.bollard,
    acc: { time: r.acc.time, vEnd: r.acc.vEnd, avg: r.acc.avg, trace: r.acc.trace },
    sprint: { time: r.sprint.time, vEnd: r.sprint.vEnd, avg: r.sprint.avg, trace: r.sprint.trace },
    slalom: { A: sl.A, Amax: sl.Amax, Ause: sl.Ause, clear: sl.clear, contacts: sl.contacts, Rreq: sl.Rreq, feasible: sl.feasible, len: sl.len,
      poles: sl.poles, path, time: sl.run.time, avg: sl.run.avg, trace: sl.run.trace },
    air: r.air
  };
}
const brief = r => ({ boll: r.bollard.peak.T, acc: r.acc.time, sl: r.slalom.run.time, spr: r.sprint.time, v: r.vSus, clear: r.slalom.clear });

function bisect(f, lo, hi, n) { // f increasing
  for (let k = 0; k < (n || 40); k++) { const m = (lo + hi) / 2; if (f(m) < 0) lo = m; else hi = m; }
  return (lo + hi) / 2;
}

self.onmessage = e => {
  const m = e.data;
  try {
    if (m.kind === 'eval') {
      postMessage({ id: m.id, kind: m.kind, res: summarize(S.evaluate(m.params)), curves: S.curves(m.params, 48) });
    } else if (m.kind === 'brief') {
      postMessage({ id: m.id, kind: m.kind, key: m.key, res: brief(S.evaluate(m.params, { fast: true })) });
    } else if (m.kind === 'sweep') {
      const out = [];
      for (let i = 0; i < m.steps; i++) {
        const v = m.lo + (m.hi - m.lo) * i / (m.steps - 1);
        const q = Object.assign({}, m.params, { [m.key]: v });
        out.push(Object.assign({ x: v }, brief(S.evaluate(q, { fast: true }))));
      }
      postMessage({ id: m.id, kind: m.kind, key: m.key, out });
    } else if (m.kind === 'sens') {
      const base = brief(S.evaluate(m.params, { fast: true })), rows = [];
      for (const k of m.keys) {
        const lo = brief(S.evaluate(Object.assign({}, m.params, { [k]: m.params[k] * (1 - m.frac) }), { fast: true }));
        const hi = brief(S.evaluate(Object.assign({}, m.params, { [k]: m.params[k] * (1 + m.frac) }), { fast: true }));
        rows.push({ k, lo, hi });
      }
      postMessage({ id: m.id, kind: m.kind, base, rows });
    } else if (m.kind === 'calib') {
      const P = Object.assign({}, S.DEFAULTS, m.params), out = {};
      if (m.vMeas > 0 && m.pMeas > 0) {
        const f = d => S.steady(S.prepare(Object.assign({}, P, { dCd: d })), m.pMeas) * -1 + m.vMeas; // increasing in d
        const d = bisect(f, 0, 2);
        out.dCd = d > 1.99 || d < 0.001 ? null : d;
      }
      if (m.tMeas > 0 && m.pBoll > 0) {
        const f = q => S.operate(S.prepare(Object.assign({}, P, { propQ: q })), m.pBoll, 0).T - m.tMeas;
        const q = bisect(f, 0.2, 2);
        out.propQ = q > 1.99 || q < 0.21 ? null : q;
      }
      postMessage({ id: m.id, kind: m.kind, out });
    }
  } catch (err) { postMessage({ id: m.id, kind: m.kind, error: String(err && err.message || err) }); }
};
