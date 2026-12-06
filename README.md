# تعليم العربية — موقع HTML ثابت

موقع لتعليم اللغة العربية (صفوف ١–٦): فهم مقروء + قواعد + AdSense.

## التشغيل المحلي

```bash
cd scripts && python3 generate_site.py
open arabic-learn/index.html
# أو
cd arabic-learn && python3 -m http.server 8080
```

## النشر على Render

1. ادفع المستودع إلى GitHub.
2. في [Render Dashboard](https://dashboard.render.com) → **New** → **Blueprint**.
3. اختر المستودع — يستخدم `render.yaml` تلقائيًا.
4. بعد النشر سيكون الرابط تقريبًا: `https://arabic-learn.onrender.com`
5. أضف الدومين في Google AdSense.

متغيرات اختيارية:

- `SITE_BASE_URL` — الرابط النهائي للموقع (لـ SEO وsitemap)

## إعادة توليد المحتوى

عدّل `scripts/content_data.py` ثم:

```bash
python3 scripts/generate_site.py
```
