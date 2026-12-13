import json
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'python'))
from gcsar_climate import Engine, adjust_rain  # noqa: E402


def read(name):
    return json.loads((ROOT / 'tests' / name).read_text(encoding='utf-8'))


class Parity(unittest.TestCase):
    def test_correction(self):
        eng = Engine()
        cases = read('correction_parity_cases.json')
        self.assertGreater(len(cases), 0)
        for c in cases:
            s, e = c['site'], c['expected']
            site = {'lat': s['lat'], 'lon': s['lon'], 'elevationM': s['elev'],
                    'siteType': s['site_type'], 'measuredWindFactor': s['measured']}
            res = eng.resolve(site)
            r = eng.correct(site, c['day'], res)
            for k, got in (('tmax', r['tmax']), ('tmin', r['tmin']), ('tdew', r['tdew']), ('rs', r['rs']),
                           ('u2', r['u2']), ('et0_raw', r['et0Raw']), ('et0', r['et0']), ('unc', r['unc'])):
                self.assertLessEqual(abs(got - e[k]), 1e-9 * max(1, abs(e[k])), f"{s['name']} {c['day']['date']} {k}")
            self.assertEqual((r['level'], res['windSource'], len(res['warnings'])),
                             (e['level'], e['wind_source'], e['n_warnings']))

    def test_rain(self):
        v = read('rain_hybrid_case.json')
        y = v['chirps']['year']
        dates, pr = [], []
        d = date(y, 1, 1)
        while d.month <= 3:
            dates.append(d.strftime('%Y%m%d'))
            pr.append(v['days'].get(d.strftime('%Y-%m'), {}).get(str(d.day), 0))
            d += timedelta(1)
        r = adjust_rain(v['lat'], v['lon'], dates, pr, v['chirps'])
        for day, want in (('20250101', 15), ('20250115', 45), ('20250305', 12)):
            self.assertAlmostEqual(r['rain'][dates.index(day)], want, places=9)
        self.assertEqual(r['months'], {'scaled': 2, 'provisional': 1})


if __name__ == '__main__':
    unittest.main()
