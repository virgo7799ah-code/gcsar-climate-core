'use strict';
/* تطبيق سطح المكتب (apps/et0-desktop): محركه نسخة مستقلة، فيُختبر هنا بالحالات المرجعية نفسها،
 * ويُتحقق أن model.js مطابق لمعاملات النواة. */
const assert = require('assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const app = path.join(__dirname, '..', 'apps', 'et0-desktop', 'app');
const eng = require(path.join(app, 'engine.js'));
const ctx = { window: {} }; vm.runInNewContext(fs.readFileSync(path.join(app, 'model.js'), 'utf8'), ctx);
const model = JSON.parse(JSON.stringify(ctx.window.GCSAR_MODEL)), core = JSON.parse(JSON.stringify(require('../data/correction_coefficients.json')));
assert.deepStrictEqual(model, core, 'apps/et0-desktop/app/model.js differs from data/correction_coefficients.json');
console.log('PASS  desktop model.js equals the core coefficients');

const near = (a, b, l) => assert(Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b)), `${l}: ${a} != ${b}`);
const cases = require('./correction_parity_cases.json'), E = new eng.Engine(model);
for (const c of cases) {
  const s = c.site, e = c.expected;
  const site = { lat: s.lat, lon: s.lon, elev: s.elev, siteType: s.site_type, measuredWindFactor: s.measured };
  const res = E.resolve(site), r = E.correct(site, c.day, res);
  for (const [k, v] of [['tmax', r.tmax], ['tmin', r.tmin], ['tdew', r.tdew], ['rs', r.rs], ['u2', r.u2], ['et0_raw', r.et0Raw], ['et0', r.et0], ['unc', r.unc]]) near(v, e[k], `${s.name} ${c.day.date} ${k}`);
  assert.deepStrictEqual([r.level, res.windSource, res.warnings.length], [e.level, e.wind_source, e.n_warnings], `${s.name} ${c.day.date}`);
}
console.log(`PASS  desktop engine parity: ${cases.length} cases`);
