'use strict';
const assert = require('assert');
const { engine, rain } = require('../js');
const cases = require('./correction_parity_cases.json');
const eng = engine();
const near = (a, b, label) => assert(Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b)), `${label}: ${a} != ${b}`);

for (const c of cases) {
  const s = c.site, e = c.expected;
  const site = { lat: s.lat, lon: s.lon, elevationM: s.elev, siteType: s.site_type, measuredWindFactor: s.measured };
  const res = eng.resolve(site), r = eng.correct(site, c.day, res);
  for (const [k, v] of [['tmax', r.tmax], ['tmin', r.tmin], ['tdew', r.tdew], ['rs', r.rs], ['u2', r.u2], ['et0_raw', r.et0Raw], ['et0', r.et0], ['unc', r.unc]]) near(v, e[k], `${s.name} ${c.day.date} ${k}`);
  assert.deepStrictEqual([r.level, res.windSource, res.warnings.length], [e.level, e.wind_source, e.n_warnings], `${s.name} ${c.day.date}`);
}
console.log(`PASS  correction parity: ${cases.length} cases`);

const v = require('./rain_hybrid_case.json'), y = v.chirps.year, dates = [], pr = [];
for (const m of ['01', '02', '03']) for (let d = 1, n = new Date(Date.UTC(y, +m, 0)).getUTCDate(); d <= n; d++) {
  dates.push(`${y}${m}${String(d).padStart(2, '0')}`); pr.push((v.days[`${y}-${m}`] || {})[d] || 0);
}
const r = rain.adjust(v.lat, v.lon, dates, pr, v.chirps), at = d => dates.indexOf(d);
near(r.rain[at('20250101')], 15, 'jan1'); near(r.rain[at('20250115')], 45, 'jan15'); near(r.rain[at('20250305')], 12, 'mar5');
assert.deepStrictEqual(r.months, { scaled: 2, provisional: 1 });
assert.strictEqual(r.src[at('20250305')], 'provisional');
console.log('PASS  hybrid rain');
