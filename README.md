# GCSAR Climate Core — نواة التصحيح المناخي

المرجع الموحّد لتصحيح بيانات NASA POWER في سوريا وجوارها، وإعادة حساب ET₀ (FAO-56) مع هامش الخطأ، ومعايرة المطر على CHIRPS.

## المحتوى
| المسار | المحتوى |
|---|---|
| `js/correction.js` | محرك التصحيح (مطابق حرفياً لنسخة منصة الري) |
| `js/rain-hybrid.js` | المطر الهجين NASA × CHIRPS دون شبكة |
| `python/gcsar_climate/` | النسخة المقابلة بلغة Python للتحليل والمحاكاة |
| `data/` | المعاملات وإحصاءات التحقق |
| `tests/` | حالات المطابقة المرجعية (سماحية 1e-9) |
| `apps/et0-desktop/` | تطبيق سطح مكتب (Electron) لحساب ET₀ المصحح؛ محركه نسخة JavaScript مستقلة تُختبر هنا |
| `tools/sync.py` | نقل النواة إلى المستودعات التابعة والتحقق من تطابقها |

## الاستعمال
```js
const { engine } = require('./js');
const site = { lat: 33.5097, lon: 36.4831, elevationM: 618, siteType: 'protected', measuredWindFactor: null };
const out = engine().correct(site, { date: '2024-01-15', tmax: 10.08, tmin: 1.85, tdew: 3.53, rs: 9.82, ws2m: 2.31 });
```
```python
from gcsar_climate import Engine      # PYTHONPATH=python
out = Engine().correct(site, day)     # نفس أسماء الحقول
```

## المستودعات التابعة
| المستودع | العلاقة |
|---|---|
| `syria-irrigation-platform` | `python tools/sync.py platform <المسار>` |
| `GCSAR-Climate-effects` (الإجهاد وسيناريوهات الغلة) | `python tools/sync.py gcsar <المسار>` |
| `yarmouk-basin` (وثائق) | لا شيفرة؛ يُذكر في التقارير رقم إصدار النواة المستعمل |

`js/rain.js` في المنصة ونسخته في GCSAR لا تنقلهما المزامنة لأنهما مرتبطان بالواجهة والأرشيف؛ أي تعديل على قاعدة المطر يُنقل يدوياً.

## الاختبار
```sh
node tests/run.js
node tests/test_desktop.js
python tools/sync_desktop.py --check
python -m unittest discover -s tests
python tools/build_data_js.py --check
```

## تحديث تطبيق سطح المكتب
بعد أي تعديل على المعاملات: `python tools/sync_desktop.py` ثم `node tests/test_desktop.js`. ملف `.github/workflows/build.yml` داخل `apps/et0-desktop/` لا يعمل هنا؛ لبناء ملف Windows انسخ المجلد إلى مستودع مستقل (انظر README التطبيق).

## قواعد التعديل
1. ترتيب الحساب ثابت: تُصحَّح المدخلات أولاً ثم يُعاد حساب ET₀، ولا يُطبَّق معامل على ET₀ النهائي.
2. المعادلات والمعاملات مصدرها كود البحث `nashabiyah-nasa-power` ومكتبة `GCSAR.ClimateCorrection`؛ لا تُعدَّل هنا يدوياً دون تعديلها هناك.
3. كل تعديل: يُرفع `VERSION`، ثم تنجح الاختبارات، ثم تُشغَّل المزامنة على المستودعات التابعة.

## حدود الاستعمال
التصحيح متحقَّق منه فقط في الخلايا والأقاليم المذكورة في المعاملات. خارجها تبقى الحرارة والرطوبة خاماً ويتسع هامش الخطأ. هذه النواة تصحّح بيانات مرصودة، وليست تصحيح انحياز لإسقاطات CMIP المستقبلية.
