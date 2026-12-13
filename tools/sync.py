"""ينسخ ملفات النواة إلى مستودع تابع، أو يتحقق من تطابقه معها.
python tools/sync.py platform ../syria-irrigation-platform [--check]
python tools/sync.py gcsar    ../GCSAR-Climate-effects     [--check]"""
import argparse
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    'platform': {
        'js/correction.js': 'js/engine/correction.js',
        'data/correction_coefficients.json': 'data/correction/correction_coefficients.json',
        'data/validation_stats.json': 'data/correction/validation_stats.json',
        'data/correction_data.js': 'data/correction/correction_data.js',
        'tests/correction_parity_cases.json': 'tests/correction_parity_cases.json',
    },
    'gcsar': {
        'js/correction.js': 'js/engine/correction.js',
        'data/correction_data.js': 'data/correction_data.js',
        'data/correction_coefficients.json': 'tests/correction_coefficients.json',
        'tests/correction_parity_cases.json': 'tests/correction_parity_cases.json',
    },
}

p = argparse.ArgumentParser()
p.add_argument('target', choices=TARGETS)
p.add_argument('path', type=Path)
p.add_argument('--check', action='store_true')
a = p.parse_args()
if not (a.path / 'index.html').is_file():
    sys.exit(f'{a.path}: not a consumer repository (index.html missing)')

drift = []
for src, dst in TARGETS[a.target].items():
    s, d = ROOT / src, a.path / dst
    if d.is_file() and filecmp.cmp(s, d, shallow=False):
        continue
    drift.append(dst)
    if not a.check:
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(s, d)

version = (ROOT / 'VERSION').read_text().strip()
if a.check and drift:
    sys.exit(f'core {version}: out of sync:\n  ' + '\n  '.join(drift))
print(f'core {version}: ' + ('in sync' if not drift else 'updated:\n  ' + '\n  '.join(drift)))
