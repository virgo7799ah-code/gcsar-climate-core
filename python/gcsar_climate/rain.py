"""المطر الهجين: توقيت NASA POWER اليومي مع المجموع الشهري من CHIRPS v3 (نقل من js/rain-hybrid.js)."""
import calendar
import math


def box_value(f, k, lat, lon):
    g = (f or {}).get('grid')
    if not g:
        return None
    i0 = math.floor((lat - g['lat0']) / g['step'])
    j0 = math.floor((lon - g['lon0']) / g['step'])
    v = f['v'][k]
    for r in (0, 1):
        for di in range(-r, r + 1):
            for dj in range(-r, r + 1):
                i, j = i0 + di, j0 + dj
                if 0 <= i < g['nlat'] and 0 <= j < g['nlon']:
                    x = v[i * g['nlon'] + j]
                    if x is not None and x >= 0:
                        return x / 10
    return None


def adjust_rain(lat, lon, dates8, pr, chirps):
    """dates8 = 'YYYYMMDD' لسنة واحدة، pr = مطر ناسا اليومي، chirps = ملف CHIRPS لتلك السنة أو None."""
    rain = list(pr)
    src = ['grid'] * len(pr)
    groups = {}
    for j, d in enumerate(dates8):
        groups.setdefault(d[:6], []).append(j)
    scaled = provisional = 0
    for ym, js in groups.items():
        y, m = int(ym[:4]), int(ym[4:6])
        key = f'{ym[:4]}-{ym[4:6]}'
        k = chirps['months'].index(key) if chirps and key in chirps['months'] else -1
        complete = len(js) == calendar.monthrange(y, m)[1] and all(pr[j] is not None for j in js)
        c = box_value(chirps, k, lat, lon) if k >= 0 else None
        if c is None or not complete:
            for j in js:
                src[j] = 'provisional'
            provisional += 1
            continue
        n = sum(pr[j] for j in js)
        if n >= 1:
            for j in js:
                rain[j] = pr[j] * (c / n)
                src[j] = 'chirps'
            scaled += 1
        else:
            for j in js:
                src[j] = 'chirps' if c < 1 else 'grid'
            if c < 1:
                scaled += 1
    return {'rain': rain, 'src': src, 'months': {'scaled': scaled, 'provisional': provisional}}
