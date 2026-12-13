'use strict';
/* مدخل Node: يحمّل المحرك دون تعديل ملفه، ويربطه بمعاملات المستودع. */
require('./correction.js');
const rain = require('./rain-hybrid.js');
const model = require('../data/correction_coefficients.json');
const C = globalThis.GCSAR.Correction;
module.exports = { Correction: C, engine: (m = model) => C.engine(m), model, rain };
