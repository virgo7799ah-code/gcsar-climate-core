"""منقول من js/correction.js معادلةً بمعادلة. أي تعديل هناك يجب أن يقابله تعديل هنا، واختبار المطابقة يتحقق من ذلك."""
import json
import math
from datetime import date
from pathlib import Path

OMEGA = 2.0 * math.pi / 365.25
DATA = Path(__file__).resolve().parents[2] / 'data' / 'correction_coefficients.json'


def load_model(path=DATA):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def harmonic(c, doy):
    v = c[0]
    k = 1
    while 2 * k <= len(c) - 1:
        v += c[2 * k - 1] * math.cos(k * OMEGA * doy) + c[2 * k] * math.sin(k * OMEGA * doy)
        k += 1
    return v


def _round4(x):
    return math.floor(x * 1e4 + 0.5) / 1e4


def cell_centre(lat, lon):
    return _round4(0.5 * math.floor(lat / 0.5 + 0.5)), _round4(0.625 * math.floor(lon / 0.625 + 0.5))


def es(t):
    return 0.6108 * math.exp(17.27 * t / (t + 237.3))


def _gamma(z):
    return 0.000665 * 101.3 * ((293.0 - 0.0065 * z) / 293.0) ** 5.26


def extraterrestrial(doy, lat_deg):
    lat = lat_deg * math.pi / 180.0
    dr = 1 + 0.033 * math.cos(2 * math.pi * doy / 365.0)
    dec = 0.409 * math.sin(2 * math.pi * doy / 365.0 - 1.39)
    ws = math.acos(-math.tan(lat) * math.tan(dec))
    return 24.0 * 60.0 / math.pi * 0.0820 * dr * (
        ws * math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.sin(ws))


def pm_terms(tmax, tmin, ea, rs, u2, rso, z):
    """حدّا بنمان–مونتيث (الإشعاعي، الهوائي) بصيغة البحث: Rs/Rso محصورة بين 0.25 و1."""
    g = _gamma(z)
    t = (tmax + tmin) / 2.0
    esd = (es(tmax) + es(tmin)) / 2.0
    delta = 4098.0 * es(t) / (t + 237.3) ** 2
    rnl = (4.903e-9 * ((tmax + 273.16) ** 4 + (tmin + 273.16) ** 4) / 2.0 * (0.34 - 0.14 * math.sqrt(ea))
           * (1.35 * min(1.0, max(0.25, rs / rso)) - 0.35))
    rn = 0.77 * rs - rnl
    den = delta + g * (1 + 0.34 * u2)
    return 0.408 * delta * rn / den, g * 900.0 / (t + 273.0) * u2 * (esd - ea) / den


def _in_box(r, lat, lon):
    b = r.get('bbox')
    return bool(b) and len(b) == 4 and b[0] <= lat <= b[2] and b[1] <= lon <= b[3]


class Engine:
    """site = {lat, lon, elevationM, siteType: protected|ordinary|exposed, measuredWindFactor: float|None}"""

    def __init__(self, model=None):
        self.model = model or load_model()

    def resolve(self, site):
        m, lat, lon = self.model, site['lat'], site['lon']
        a, b = cell_centre(lat, lon)
        cell = next((c for c in m['cells']
                     if abs(a - c['cell_lat']) < 1e-6 and abs(b - c['cell_lon']) < 1e-6), None)
        region = None if cell else next((r for r in m['regions'] if _in_box(r, lat, lon)), None)
        level = 3 if cell else 2 if region else 1
        key = site.get('siteType') or 'ordinary'
        measured = site.get('measuredWindFactor')
        factor = 1.0
        if measured is not None and math.isfinite(measured):
            source, factor, unc = 'measured', measured, 0
        elif cell and cell.get('u2') and cell.get('site_type') == key:
            source, unc = 'cell', 0
        else:
            d = m['wind_defaults'][key]
            source, factor, unc = 'default', d['factor'], d['uncertainty_pct']
        warnings = [l['message_ar'] for l in m['limits']
                    if l['lat'][0] <= lat <= l['lat'][1] and l['lon'][0] <= lon <= l['lon'][1]]
        if cell:
            warnings += cell.get('notes_ar') or []
        if cell and cell.get('u2') and source == 'default':
            warnings.append(f'معادلة رياح الخلية خاصة بموقع «{cell["site_type"]}»؛ استُخدم المعامل الافتراضي لنوع موقعك')
        if level == 1:
            warnings.append('لا محطة مرجعية في الخلية ولا إقليم معتمد: الحرارة والرطوبة من ناسا دون تصحيح؛ الهامش واسع')
        if source == 'default':
            warnings.append('الرياح بمعامل افتراضي: قياس رياح لسنة واحدة في الموقع يضيّق هامش الخطأ أكثر من أي تصحيح آخر')
        return {'level': level, 'cell': cell, 'region': region, 'windSource': source,
                'windFactor': factor, 'windUncertaintyPct': unc, 'warnings': warnings}

    def correct(self, site, day, r=None):
        """day = {date: 'YYYY-MM-DD', tmax, tmin, tdew, rs, ws2m} من NASA POWER (مجتمع AG)."""
        r = r or self.resolve(site)
        d = date.fromisoformat(str(day['date'])[:10])
        doy = d.timetuple().tm_yday
        cell, region, z = r['cell'], r['region'], site['elevationM']

        def coef(k):
            return (cell or {}).get(k) or (region or {}).get(k)

        def add(k):
            c = coef(k)
            return day[k] + harmonic(c, doy) if c else day[k]

        tmax, tmin = add('tmax'), add('tmin')
        tdew = min(add('tdew'), tmin)
        rs = day['rs'] * harmonic(cell['rs'], doy) if cell and cell.get('rs') else day['rs']
        u2 = day['ws2m'] * (harmonic(cell['u2'], doy) if r['windSource'] == 'cell' else r['windFactor'])
        rso = (0.75 + 2e-5 * z) * extraterrestrial(doy, site['lat'])
        et0_raw = sum(pm_terms(day['tmax'], day['tmin'], es(min(day['tdew'], day['tmin'])),
                               day['rs'], day['ws2m'], rso, z))
        radiative, aero = pm_terms(tmax, tmin, es(tdew), rs, u2, rso, z)
        et0 = radiative + aero
        rmse = (cell or {}).get('et0_rmse_mm_monthly')
        if r['level'] == 3 and rmse and len(rmse) == 12:
            base = rmse[d.month - 1]
        else:
            base = self.model['uncertainty_defaults']['regional_mm' if r['level'] == 2 else 'raw_t_rh_mm']
        unc = math.hypot(base, r['windUncertaintyPct'] / 100.0 * aero)
        return {'date': day['date'], 'tmax': tmax, 'tmin': tmin, 'tdew': tdew, 'rs': rs, 'u2': u2,
                'et0Raw': et0_raw, 'et0': et0, 'unc': unc, 'et0Low': max(0.0, et0 - unc),
                'et0High': et0 + unc, 'level': r['level']}

    def correct_series(self, site, days):
        r = self.resolve(site)
        return [self.correct(site, d, r) for d in days]
