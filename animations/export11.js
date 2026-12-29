// Data for episode 11 (race day is a measurement): how far each guessed number moves each event, from the live engine.
const S = require(require('path').join(__dirname, '..', 'sim', 'engine.js'));
const base = Object.assign({}, S.DEFAULTS);
const ev = o => { const r = S.evaluate(Object.assign({}, base, o)); return { boll: r.bollard.peak.T, t50: r.acc.time, t200: r.sprint.time, R: r.c.Rmin, clear: r.slalom.clear, sl: r.slalom.run.time }; };
const b = ev({});
// guess: [label, parameter, low, high]
const G = [['prop', 'propQ', 0.8, 1.0], ['dCd', 'dCd', 0, 0.2], ['f', 'entrain', 0.5, 1.0], ['gain', 'turnGain', 1, 3]];
const out = { base: b, guess: {} };
for (const [id, key, lo, hi] of G) {
  const a = ev({ [key]: lo }), z = ev({ [key]: hi });
  const swing = k => Math.abs(z[k] - a[k]) / b[k] * 100;
  out.guess[id] = { key, lo, hi, model: base[key], a, z, swing: { boll: swing('boll'), t200: swing('t200'), t50: swing('t50'), R: swing('R') } };
}
require('fs').writeFileSync(require('path').join(__dirname, 'data11.json'), JSON.stringify(out));
console.log(JSON.stringify(out, (k, v) => typeof v === 'number' ? +v.toFixed(2) : v, 1));
