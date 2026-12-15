# ET₀ المصحح — تطبيق سطح المكتب

نسخة سطح مكتب (Electron) من تطبيق ET₀ المصحح من بيانات NASA POWER. تعمل على Windows وmacOS وLinux.
يلزم اتصال بالإنترنت لجلب بيانات NASA POWER والارتفاع والخرائط.

## التشغيل المباشر (للتجربة)
1. ثبّت Node.js (الإصدار 18 أو أحدث) من nodejs.org
2. في مجلد المشروع:
   npm install
   npm start

## إنشاء ملف تنفيذي
   npm run dist:win     # ملف .exe محمول + مثبّت (Windows)
   npm run dist:mac     # .dmg (على جهاز Mac)
   npm run dist:linux   # AppImage (على Linux)
الناتج في مجلد dist/. ابنِ كل نظام على نظامه نفسه.

## تحديث التطبيق
مجلد app/ هو التطبيق نفسه (index.html وapp.js وmodel.js ...). استبدل ملفاته بنسخة أحدث ثم أعد البناء.

## أسهل طريقة: بناء تلقائي على GitHub (بدون تثبيت أي شيء)
1. أنشئ مستودعاً جديداً على github.com وارفع كل محتويات هذا المجلد (بما فيه المجلد المخفي .github).
2. افتح تبويب Actions ← Build Windows app ← Run workflow.
3. بعد دقائق، افتح التشغيل المكتمل ونزّل ET0-windows من قسم Artifacts: ستجد الملف المحمول والمثبّت.
4. وزّع الملف على أي جهاز ويندوز.
