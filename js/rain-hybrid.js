/* المطر الهجين: توقيت NASA POWER اليومي مع المجموع الشهري من CHIRPS v3.
 * نواة حسابية فقط (دون شبكة أو تخزين) منقولة من js/rain.js في syria-irrigation-platform. */
(function (root) {
  'use strict';
  function boxValue(f, k, lat, lon) {
    const g = f && f.grid; if (!g) return null;
    const i0 = Math.floor((lat - g.lat0) / g.step), j0 = Math.floor((lon - g.lon0) / g.step), v = f.v[k];
    for (let r = 0; r <= 1; r++) for (let di = -r; di <= r; di++) for (let dj = -r; dj <= r; dj++) {
      const i = i0 + di, j = j0 + dj;
      if (i < 0 || j < 0 || i >= g.nlat || j >= g.nlon) continue;
      const x = v[i * g.nlon + j]; if (x >= 0) return x / 10;
    }
    return null;
  }
  const dim = (y, m) => new Date(Date.UTC(y, m, 0)).getUTCDate();
  /** dates8 = 'YYYYMMDD' لسنة واحدة، pr = مطر ناسا اليومي، f = ملف CHIRPS لتلك السنة (أو null). */
  function adjust(lat, lon, dates8, pr, f) {
    const rain = pr.map(v => v ?? null), src = pr.map(() => 'grid'), groups = new Map();
    let scaled = 0, provisional = 0;
    dates8.forEach((d, j) => { const k = d.slice(0, 6); if (!groups.has(k)) groups.set(k, []); groups.get(k).push(j); });
    for (const [ym, js] of groups) {
      const mk = `${ym.slice(0, 4)}-${ym.slice(4, 6)}`, k = f ? f.months.indexOf(mk) : -1;
      const complete = js.length === dim(+ym.slice(0, 4), +ym.slice(4, 6)) && js.every(j => pr[j] !== null && pr[j] !== undefined);
      const c = k >= 0 ? boxValue(f, k, lat, lon) : null;
      if (c === null || !complete) { js.forEach(j => { src[j] = 'provisional'; }); provisional++; continue; }
      const n = js.reduce((a, j) => a + pr[j], 0);
      if (n >= 1) { const fac = c / n; js.forEach(j => { rain[j] = pr[j] * fac; src[j] = 'chirps'; }); scaled++; }
      else { js.forEach(j => { src[j] = c < 1 ? 'chirps' : 'grid'; }); if (c < 1) scaled++; }
    }
    return { rain, src, months: { scaled, provisional } };
  }
  const api = { adjust, boxValue };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else (root.GCSAR = root.GCSAR || {}).RainHybrid = api;
})(typeof window !== 'undefined' ? window : globalThis);
