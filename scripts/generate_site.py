# -*- coding: utf-8 -*-
"""توليد موقع تعليم العربية HTML ثابت بالكامل."""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import date
from pathlib import Path

from content_data import GRADES, GRAMMAR, PASSAGES, SITE

REPO_ROOT = Path(__file__).resolve().parents[1]
ROOT = REPO_ROOT / "arabic-learn"
BASE = ""  # مسارات نسبية
TODAY = date.today().isoformat()
# استخدم SITE_BASE_URL عند النشر (Render) حتى تكون روابط canonical/sitemap مطلقة
SITE_BASE_URL = os.environ.get("SITE_BASE_URL", "https://arabic-learn.onrender.com").rstrip("/")

# Freemium بدون قاعدة بيانات
FREE_PASSAGES_PER_GRADE = 10
PAYPAL_EMAIL = "anas@zmnsoft.net"
PAYPAL_AMOUNT = "29"
PAYPAL_CURRENCY = "ILS"
PASSWORD_FILE = REPO_ROOT / "secrets" / "member-password.txt"


def abs_url(path: str) -> str:
    if not path.startswith("/"):
        path = "/" + path
    return f"{SITE_BASE_URL}{path}"


def load_member_password() -> str:
    env_pw = os.environ.get("MEMBER_PASSWORD", "").strip()
    if env_pw:
        return env_pw
    example = REPO_ROOT / "secrets" / "member-password.txt.example"
    if PASSWORD_FILE.exists():
        line = PASSWORD_FILE.read_text(encoding="utf-8").strip().splitlines()[0].strip()
        if line:
            return line
    if example.exists():
        return example.read_text(encoding="utf-8").strip().splitlines()[0].strip()
    return "ArabicLearn2026"


def password_sha256() -> str:
    return hashlib.sha256(load_member_password().encode("utf-8")).hexdigest()


def passage_index(passage: dict) -> int:
    m = re.search(r"-(\d+)$", passage.get("slug", ""))
    return int(m.group(1)) if m else 999


def is_free_passage(passage: dict) -> bool:
    return passage_index(passage) <= FREE_PASSAGES_PER_GRADE


def premium_config_script() -> str:
    return (
        "<script>window.ARABIC_PREMIUM="
        + json.dumps(
            {
                "passwordHash": password_sha256(),
                "paypalEmail": PAYPAL_EMAIL,
                "amount": PAYPAL_AMOUNT,
                "currency": PAYPAL_CURRENCY,
                "freePerGrade": FREE_PASSAGES_PER_GRADE,
            },
            ensure_ascii=False,
        )
        + ";</script>"
    )


def paypal_pay_url() -> str:
    # زر دفع PayPal بسيط (تحويل/شراء) إلى البريد المحدد فقط
    from urllib.parse import urlencode

    q = urlencode(
        {
            "cmd": "_xclick",
            "business": PAYPAL_EMAIL,
            "item_name": "اشتراك تعليم العربية — فتح المحتوى المدفوع",
            "amount": PAYPAL_AMOUNT,
            "currency_code": PAYPAL_CURRENCY,
            "no_shipping": "1",
            "lc": "ar_EG",
        }
    )
    return f"https://www.paypal.com/cgi-bin/webscr?{q}"

# Google AdSense — استبدل/أضف وحدات جديدة هنا عند توفرها
ADSENSE_CLIENT = "ca-pub-4458870831293772"
ADSENSE_SLOTS = {
    "top": "4504084615",  # arabic-top
    "middle": "7840694391",  # arabic-middle
    "bottom": "9676520241",  # arabic-bottom
}


def adsense_head() -> str:
    return f"""<meta name="google-adsense-account" content="{ADSENSE_CLIENT}">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>"""


def adsense_unit(slot_key: str, label: str = "") -> str:
    slot = ADSENSE_SLOTS.get(slot_key) or ""
    if not slot:
        return ""
    note = f'<!-- {label or slot_key} -->\n' if label or slot_key else ""
    return f"""
<aside class="ad-slot no-print" aria-label="إعلان">
{note}<ins class="adsbygoogle"
     style="display:block"
     data-ad-client="{ADSENSE_CLIENT}"
     data-ad-slot="{slot}"
     data-ad-format="auto"
     data-full-width-responsive="true"></ins>
<script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
</aside>
"""


def rel(from_dir: Path, to_file: Path) -> str:
    return Path(to_file).relative_to(from_dir).as_posix() if False else (
        "/".join([".."] * len(from_dir.relative_to(ROOT).parts) + [to_file.relative_to(ROOT).as_posix()])
        if from_dir != ROOT
        else to_file.relative_to(ROOT).as_posix()
    )


def asset(page_dir: Path, name: str) -> str:
    depth = len(page_dir.relative_to(ROOT).parts)
    prefix = "../" * depth if depth else ""
    return f"{prefix}{name}"


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def layout(
    page_dir: Path,
    title: str,
    description: str,
    body: str,
    *,
    canonical_path: str,
    breadcrumbs: list[tuple[str, str]] | None = None,
    json_ld: dict | None = None,
    extra_head: str = "",
    body_class: str = "",
) -> str:
    css = asset(page_dir, "css/style.css")
    js = asset(page_dir, "js/site.js")
    premium_js = asset(page_dir, "js/premium.js")
    home = asset(page_dir, "index.html")
    about = asset(page_dir, "about.html")
    grades_hub = asset(page_dir, "grades.html")
    pricing = asset(page_dir, "pricing.html")
    unlock = asset(page_dir, "unlock.html")
    sitemap_page = asset(page_dir, "sitemap.html")

    crumbs_html = ""
    if breadcrumbs:
        items = []
        for i, (label, href) in enumerate(breadcrumbs):
            if href and i < len(breadcrumbs) - 1:
                items.append(f'<li><a href="{href}">{esc(label)}</a></li>')
            else:
                items.append(f"<li aria-current=\"page\">{esc(label)}</li>")
        crumbs_html = f'<nav aria-label="مسار الصفحة"><ol class="breadcrumb">{"".join(items)}</ol></nav>'

    ld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": title,
        "description": description,
        "inLanguage": "ar",
        "isPartOf": {
            "@type": "WebSite",
            "name": SITE["name"],
            "description": SITE["description"],
        },
    }
    if json_ld:
        ld.update(json_ld)

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="index,follow">
<meta name="language" content="Arabic">
<meta name="author" content="{esc(SITE['name'])}">
<link rel="canonical" href="{esc(abs_url(canonical_path))}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(abs_url(canonical_path))}">
<meta property="og:locale" content="ar_AR">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<link rel="stylesheet" href="{css}">
{adsense_head()}
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
{extra_head}
</head>
<body class="{esc(body_class)}">
<a class="visually-hidden" href="#main">تخطي إلى المحتوى</a>
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="{home}">{esc(SITE['name'])}<span>{esc(SITE['tagline'])}</span></a>
    <nav aria-label="القائمة الرئيسية">
      <ul class="nav">
        <li><a href="{home}">الرئيسية</a></li>
        <li><a href="{grades_hub}">الصفوف</a></li>
        <li><a href="{pricing}">الاشتراك</a></li>
        <li><a href="{unlock}">فتح المحتوى</a></li>
        <li><a href="{about}">عن الموقع</a></li>
        <li><a href="{sitemap_page}">خريطة الموقع</a></li>
      </ul>
    </nav>
  </div>
</header>
<main id="main" class="wrap">
{crumbs_html}
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div>
      <h2>{esc(SITE['name'])}</h2>
      <p>مواد عربية للصفوف ١–٦: فهم مقروء وقواعد، صفحات HTML ثابتة بدون قاعدة بيانات.</p>
    </div>
    <div>
      <h2>تصفح</h2>
      <ul>
        <li><a href="{grades_hub}">كل الصفوف</a></li>
        <li><a href="{pricing}">الاشتراك / PayPal</a></li>
        <li><a href="{unlock}">إدخال كلمة المرور</a></li>
        <li><a href="{about}">عن الموقع</a></li>
        <li><a href="{sitemap_page}">خريطة الموقع</a></li>
      </ul>
    </div>
    <div>
      <h2>الصفوف</h2>
      <ul>
        {''.join(f'<li><a href="{asset(page_dir, f"grades/{g}/index.html")}">{esc(info["name"])}</a></li>' for g, info in GRADES.items())}
      </ul>
    </div>
    <p class="footer-note">© {TODAY[:4]} {esc(SITE['name'])} — محتوى تعليمي للاستخدام المدرسي والمنزلي. حدّثت الصفحات بتاريخ {TODAY}.</p>
  </div>
</footer>
{premium_config_script()}
<script src="{premium_js}" defer></script>
<script src="{js}" defer></script>
</body>
</html>
"""


def write(path: Path, html: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def render_questions(questions: list, panel_id: str) -> str:
    blocks = []
    answers = []
    for i, q in enumerate(questions, 1):
        qtype = "اختيار من متعدد" if q["type"] == "mcq" else "سؤال تحريري"
        opts = ""
        if q["type"] == "mcq" and q.get("options"):
            lis = []
            for opt in q["options"]:
                cls = ' class="correct"' if opt == q["answer"] else ""
                # لا نظهر الصحيح إلا داخل لوحة الإجابات — في العرض العام بلا class
                lis.append(f"<li>{esc(opt)}</li>")
            opts = f'<ul class="options">{"".join(lis)}</ul>'
        else:
            opts = '<p class="meta-row">أجب تحريريًا في دفترك أو في ورقة العمل بعد التنزيل.</p>'
        blocks.append(
            f'<article class="q-item" id="{panel_id}-q{i}">'
            f'<div class="q-type">{qtype}</div>'
            f"<h3>سؤال {i}: {esc(q['text'])}</h3>{opts}</article>"
        )
        ans_extra = ""
        if q["type"] == "mcq" and q.get("options"):
            ans_extra = (
                '<ul class="options">'
                + "".join(
                    f'<li class="correct">{esc(o)}</li>' if o == q["answer"] else f"<li>{esc(o)}</li>"
                    for o in q["options"]
                )
                + "</ul>"
            )
        answers.append(
            f'<div class="answer-box"><strong>إجابة السؤال {i}:</strong> {esc(q["answer"])}'
            f'<br><span>{esc(q.get("explanation", ""))}</span>{ans_extra}</div>'
        )
    return (
        f'<section class="questions" aria-labelledby="{panel_id}-title">'
        f'<h2 id="{panel_id}-title">الأسئلة</h2>'
        f'{"".join(blocks)}'
        f'<div class="answer-toggle no-print">'
        f'<button type="button" class="btn btn-secondary" data-toggle-answers="{panel_id}-answers" aria-expanded="false">إظهار الإجابات النموذجية</button>'
        f"</div>"
        f'<div id="{panel_id}-answers" class="answer-panel" hidden>'
        f"<h2>الإجابات النموذجية</h2>{''.join(answers)}</div>"
        f"</section>"
    )


def build_passage_page(grade: int, passage: dict) -> None:
    info = GRADES[grade]
    page_dir = ROOT / "grades" / str(grade) / "qiraa"
    path = page_dir / f"{passage['slug']}.html"
    home = asset(page_dir, "index.html")
    grade_home = asset(page_dir, f"grades/{grade}/index.html")
    qiraa_home = asset(page_dir, f"grades/{grade}/qiraa/index.html")
    paras = "".join(f"<p>{esc(p)}</p>" for p in passage["text"])
    panel = f"p-{grade}-{passage['slug']}"
    download_id = f"dl-{panel}"
    free = is_free_passage(passage)
    pricing = asset(page_dir, "pricing.html")
    unlock = asset(page_dir, "unlock.html")
    request_access = asset(page_dir, "request-access.html")
    access_badge = (
        '<span class="badge">مجاني</span>'
        if free
        else '<span class="badge badge-accent">مدفوع</span>'
    )
    gate = ""
    body_class = ""
    content_hidden = ""
    if not free:
        body_class = "premium-locked"
        content_hidden = " hidden"
        gate = f"""
<section id="premium-gate" class="article premium-gate no-print">
  <h2>هذه القطعة ضمن الاشتراك</h2>
  <p>المتاح مجانًا: أول {FREE_PASSAGES_PER_GRADE} قطع لكل صف. لفتح بقية القطع ادفع عبر <strong>PayPal فقط</strong> إلى <strong>{PAYPAL_EMAIL}</strong> ثم استلم كلمة المرور بالبريد.</p>
  <div class="hero-actions">
    <a class="btn btn-primary" href="{pricing}">الدفع عبر PayPal</a>
    <a class="btn btn-secondary" href="{request_access}">طلب كلمة المرور بعد الدفع</a>
    <a class="btn btn-accent" href="{unlock}">عندي كلمة المرور</a>
  </div>
</section>
"""
    main_content = f"""
<div id="premium-content"{content_hidden}>
  <figure class="passage-hero no-print">
    <img src="{asset(page_dir, 'images/' + passage.get('image', 'books') + '.svg')}" width="120" height="120" alt="" loading="lazy">
  </figure>
  {adsense_unit("top", "arabic-top") if free else ""}
  <div class="toolbar no-print print-actions">
    <button type="button" class="btn btn-primary" data-print data-print-title="{esc(passage['title'])} - {esc(info['name'])}">طباعة أو حفظ PDF</button>
    <button type="button" class="btn btn-secondary" data-print data-print-answers data-print-title="{esc(passage['title'])} - إجابات - {esc(info['name'])}">طباعة مع الإجابات</button>
    <button type="button" class="btn btn-accent" data-download="{download_id}" data-filename="{esc(passage['title'])}-صف-{grade}">تنزيل HTML</button>
    <a class="btn btn-secondary" href="{qiraa_home}">كل قطع الصف</a>
  </div>
  <p class="print-hint no-print">للطباعة على الطابعة أو حفظ ملف PDF: اضغط الزر ثم اختر الطابعة، أو اختر <strong>Save as PDF</strong> / <strong>Microsoft Print to PDF</strong> من قائمة الطابعات.</p>
  <div id="{download_id}" class="print-sheet">
    <p class="print-only print-sheet-meta">{esc(info['name'])} — فهم مقروء</p>
    <div class="passage" aria-label="نص القطعة">{paras}</div>
    {adsense_unit("middle", "arabic-middle") if free else ""}
    {render_questions(passage['questions'], panel)}
  </div>
  {adsense_unit("bottom", "arabic-bottom") if free else ""}
</div>
"""
    body = f"""
<section class="article">
  <div class="meta-row">
    <span class="badge">{esc(info['name'])}</span>
    <span class="badge badge-accent">فهم مقروء</span>
    {access_badge}
  </div>
  <h1>{esc(passage['title'])}</h1>
  <p class="no-print">{esc(passage['summary'])}</p>
  {gate}
  {main_content}
</section>
"""
    html = layout(
        page_dir,
        f"{passage['title']} | فهم مقروء {info['name']} | {SITE['name']}",
        f"قطعة فهم مقروء ل{info['name']}: {passage['summary']} مع أسئلة اختيار من متعدد وتحريرية وقابلة للتنزيل.",
        body,
        canonical_path=f"/grades/{grade}/qiraa/{passage['slug']}.html",
        breadcrumbs=[
            ("الرئيسية", home),
            (info["name"], grade_home),
            ("فهم مقروء", qiraa_home),
            (passage["title"], ""),
        ],
        json_ld={
            "@type": "LearningResource",
            "educationalLevel": info["name"],
            "learningResourceType": "Reading comprehension",
            "inLanguage": "ar",
        },
        body_class=body_class,
        extra_head="" if free else '<meta name="robots" content="noindex,follow">',
    )
    write(path, html)


def build_grammar_page(grade: int, topic: dict) -> None:
    info = GRADES[grade]
    page_dir = ROOT / "grades" / str(grade) / "qawaid"
    path = page_dir / f"{topic['slug']}.html"
    home = asset(page_dir, "index.html")
    grade_home = asset(page_dir, f"grades/{grade}/index.html")
    qawaid_home = asset(page_dir, f"grades/{grade}/qawaid/index.html")
    rules = "".join(f"<li>{esc(r)}</li>" for r in topic["rules"])
    examples = "".join(f"<li>{esc(e)}</li>" for e in topic["examples"])
    # reuse question renderer shape
    qs = []
    for ex in topic["exercises"]:
        qs.append(
            {
                "type": ex["type"],
                "text": ex["text"],
                "options": ex.get("options"),
                "answer": ex["answer"],
                "explanation": "راجع القاعدة أعلاه.",
            }
        )
    panel = f"g-{grade}-{topic['slug']}"
    body = f"""
<article class="article">
  <div class="meta-row">
    <span class="badge">{esc(info['name'])}</span>
    <span class="badge badge-accent">قواعد اللغة</span>
  </div>
  <h1>{esc(topic['title'])}</h1>
  <p class="no-print">{esc(topic['intro'])}</p>
  {adsense_unit("top", "arabic-top")}
  <div class="toolbar no-print print-actions">
    <button type="button" class="btn btn-primary" data-print data-print-title="{esc(topic['title'])} - {esc(info['name'])}">طباعة أو حفظ PDF</button>
    <button type="button" class="btn btn-secondary" data-print data-print-answers data-print-title="{esc(topic['title'])} - إجابات - {esc(info['name'])}">طباعة مع الإجابات</button>
    <a class="btn btn-secondary" href="{qawaid_home}">كل دروس القواعد</a>
  </div>
  <p class="print-hint no-print">للطباعة أو حفظ PDF اختر الطابعة أو <strong>Save as PDF</strong> من نافذة الطباعة.</p>
  <div class="rule-box">
    <h2>القاعدة</h2>
    <ul>{rules}</ul>
  </div>
  <h2>أمثلة</h2>
  <ul class="examples">{examples}</ul>
  <div class="exercise">
    {render_questions(qs, panel)}
  </div>
</article>
"""
    html = layout(
        page_dir,
        f"{topic['title']} | قواعد {info['name']} | {SITE['name']}",
        f"درس قواعد ل{info['name']}: {topic['title']}. {topic['intro']} مع أمثلة وتمارين.",
        body,
        canonical_path=f"/grades/{grade}/qawaid/{topic['slug']}.html",
        breadcrumbs=[
            ("الرئيسية", home),
            (info["name"], grade_home),
            ("القواعد", qawaid_home),
            (topic["title"], ""),
        ],
        json_ld={
            "@type": "LearningResource",
            "educationalLevel": info["name"],
            "learningResourceType": "Grammar lesson",
            "inLanguage": "ar",
        },
    )
    write(path, html)


def build_grade_indexes() -> None:
    for grade, info in GRADES.items():
        page_dir = ROOT / "grades" / str(grade)
        home = asset(page_dir, "index.html")
        passages = PASSAGES[grade]
        grammar = GRAMMAR[grade]
        p_links = "".join(
            '<li><a class="list-row" href="qiraa/{slug}.html">'
            '<img class="list-icon" src="{icon}" width="40" height="40" alt="" loading="lazy">'
            '<span class="list-text"><strong>{title}</strong> {badge}'
            '<span class="meta">{summary}</span></span></a></li>'.format(
                slug=esc(p["slug"]),
                icon=asset(page_dir, "images/{}.svg".format(p.get("image", "books"))),
                title=esc(p["title"]),
                summary=esc(p["summary"]),
                badge='<span class="badge">مجاني</span>' if is_free_passage(p) else '<span class="badge badge-accent">مدفوع</span>',
            )
            for p in passages
        )
        g_links = "".join(
            f'<li><a href="qawaid/{esc(t["slug"])}.html">{esc(t["title"])}<span class="meta">{esc(t["intro"])}</span></a></li>'
            for t in grammar
        )
        body = f"""
<section class="hero hero-split">
  <div class="hero-copy">
    <p class="hero-brand">{esc(info['name'])}</p>
    <h1>مواد اللغة العربية — فهم مقروء وقواعد</h1>
    <p>محتوى مناسب تقريبًا لأعمار {esc(info['age'])}: {len(passages)} قطعة متدرجة المستوى مع أسئلة وتنزيل/طباعة، ودروس قواعد وتمارين.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="qiraa/index.html">قطع الفهم المقروء ({len(passages)})</a>
      <a class="btn btn-secondary" href="qawaid/index.html">دروس القواعد ({len(grammar)})</a>
    </div>
  </div>
  <div class="hero-visual no-print" aria-hidden="true">
    <img src="{asset(page_dir, f'images/grade-{grade}.svg')}" width="160" height="160" alt="">
  </div>
</section>
<section class="section">
  <h2 class="section-title">قطع الفهم المقروء</h2>
  <ul class="list-links">{p_links}</ul>
</section>
<section class="section">
  <h2 class="section-title">دروس القواعد</h2>
  <ul class="list-links">{g_links}</ul>
</section>
"""
        write(
            page_dir / "index.html",
            layout(
                page_dir,
                f"{info['name']} | لغة عربية | {SITE['name']}",
                f"صفحة {info['name']} في تعليم العربية: فهرس قطع الفهم المقروء ودروس القواعد مع تمارين.",
                body,
                canonical_path=f"/grades/{grade}/index.html",
                breadcrumbs=[("الرئيسية", home), ("الصفوف", asset(page_dir, "grades.html")), (info["name"], "")],
            ),
        )

        # qiraa index
        qdir = page_dir / "qiraa"
        body_q = f"""
<section class="article">
  <h1>فهم مقروء — {esc(info['name'])}</h1>
  <p>اختر قطعة، درّب الفهم عبر الأسئلة، ثم نزّل ورقة العمل HTML للاستخدام دون اتصال.</p>
  <ul class="list-links">{p_links}</ul>
</section>
"""
        write(
            qdir / "index.html",
            layout(
                qdir,
                f"فهم مقروء {info['name']} | {SITE['name']}",
                f"فهرس قطع الفهم المقروء ل{info['name']} مع أسئلة وتنزيل.",
                body_q,
                canonical_path=f"/grades/{grade}/qiraa/index.html",
                breadcrumbs=[
                    ("الرئيسية", asset(qdir, "index.html")),
                    (info["name"], asset(qdir, f"grades/{grade}/index.html")),
                    ("فهم مقروء", ""),
                ],
            ),
        )

        # qawaid index
        gdir = page_dir / "qawaid"
        g_links_local = "".join(
            f'<li><a href="{esc(t["slug"])}.html">{esc(t["title"])}<span class="meta">{esc(t["intro"])}</span></a></li>'
            for t in grammar
        )
        # fix qiraa links in grade page used absolute to qiraa/ — for qiraa index need local
        p_links_local = "".join(
            '<li><a class="list-row" href="{slug}.html">'
            '<img class="list-icon" src="{icon}" width="40" height="40" alt="" loading="lazy">'
            '<span class="list-text"><strong>{title}</strong> {badge}'
            '<span class="meta">{summary}</span></span></a></li>'.format(
                slug=esc(p["slug"]),
                icon=asset(qdir, "images/{}.svg".format(p.get("image", "books"))),
                title=esc(p["title"]),
                summary=esc(p["summary"]),
                badge='<span class="badge">مجاني</span>' if is_free_passage(p) else '<span class="badge badge-accent">مدفوع</span>',
            )
            for p in passages
        )
        # rewrite qiraa index with local links
        level_notes = {
            1: "جمل قصيرة جدًا وكلمات حسّية وأسئلة مباشرة من النص.",
            2: "فقرات أوضح قليلًا مع سبب بسيط ونتيجة.",
            3: "نصوص أطول تربط الأحداث بالقيم وتطلب تفسيرًا أوليًا.",
            4: "وصف أغنى ومفردات أوسع وأسئلة استدلال خفيفة.",
            5: "نصوص متعددة الفقرات مع تحليل وتمييز رأي/خبر.",
            6: "كثافة أعلى: نقد، رمز، تقرير، ومسؤولية رقمية/اجتماعية.",
        }
        body_q = f"""
<section class="article">
  <h1>فهم مقروء — {esc(info['name'])}</h1>
  <p>اختر قطعة، درّب الفهم عبر الأسئلة، ثم نزّل ورقة العمل أو اطبعها/احفظها PDF.</p>
  <p class="print-hint no-print"><strong>مستوى هذا الصف:</strong> {esc(level_notes[grade])}</p>
  <ul class="list-links">{p_links_local}</ul>
</section>
"""
        write(
            qdir / "index.html",
            layout(
                qdir,
                f"فهم مقروء {info['name']} | {SITE['name']}",
                f"فهرس قطع الفهم المقروء ل{info['name']} مع أسئلة وتنزيل.",
                body_q,
                canonical_path=f"/grades/{grade}/qiraa/index.html",
                breadcrumbs=[
                    ("الرئيسية", asset(qdir, "index.html")),
                    (info["name"], asset(qdir, f"grades/{grade}/index.html")),
                    ("فهم مقروء", ""),
                ],
            ),
        )

        body_g = f"""
<section class="article">
  <h1>قواعد اللغة — {esc(info['name'])}</h1>
  <p>دروس مرتبة مع أمثلة وتمارين اختيار من متعدد وتحريرية.</p>
  <ul class="list-links">{g_links_local}</ul>
</section>
"""
        write(
            gdir / "index.html",
            layout(
                gdir,
                f"قواعد {info['name']} | {SITE['name']}",
                f"فهرس دروس قواعد اللغة العربية ل{info['name']}.",
                body_g,
                canonical_path=f"/grades/{grade}/qawaid/index.html",
                breadcrumbs=[
                    ("الرئيسية", asset(gdir, "index.html")),
                    (info["name"], asset(gdir, f"grades/{grade}/index.html")),
                    ("القواعد", ""),
                ],
            ),
        )


def build_home_and_static() -> None:
    page_dir = ROOT
    cards = "".join(
        f"""
        <article class="card card-visual">
          <a class="card-link" href="grades/{g}/index.html">
            <img class="card-icon" src="images/grade-{g}.svg" width="72" height="72" alt="" loading="lazy">
            <span class="badge">{esc(info['age'])}</span>
            <h2>{esc(info['name'])}</h2>
            <p>{len(PASSAGES[g])} قطعة فهم مقروء · {len(GRAMMAR[g])} دروس قواعد</p>
          </a>
        </article>"""
        for g, info in GRADES.items()
    )
    body = f"""
<section class="hero hero-split">
  <div class="hero-copy">
    <p class="hero-brand">{esc(SITE['name'])}</p>
    <h1>{esc(SITE['tagline'])}</h1>
    <p>{esc(SITE['description'])}</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="grades.html">ابدأ حسب الصف</a>
      <a class="btn btn-secondary" href="grades/1/qiraa/index.html">أول قطعة فهم مقروء</a>
    </div>
  </div>
  <div class="hero-visual no-print" aria-hidden="true">
    <img src="images/hero.svg" width="800" height="420" alt="">
  </div>
</section>
{adsense_unit("top", "arabic-top")}
<section class="section">
  <h2 class="section-title">اختر صفك</h2>
  <p class="section-lead">كل صف فيه ٥٠ قطعة: أول {FREE_PASSAGES_PER_GRADE} مجانية، والباقي باشتراك عبر PayPal فقط. القواعد متاحة للتصفح.</p>
  <div class="grid">{cards}</div>
</section>
<section class="section">
  <h2 class="section-title">ماذا ستجد؟</h2>
  <div class="grid grid-2">
    <article class="card card-visual"><img class="card-icon" src="images/qiraa.svg" width="64" height="64" alt=""><h3>فهم مقروء</h3><p>٣٠٠ قطعة متدرجة؛ مجاني للتجربة ثم اشتراك PayPal لفتح الباقي مع الطباعة والتنزيل.</p></article>
    <article class="card card-visual"><img class="card-icon" src="images/qawaid.svg" width="64" height="64" alt=""><h3>قواعد اللغة</h3><p>دروس مبسطة من الحروف والجمل إلى النواسخ والأساليب، مع أمثلة وتمارين.</p></article>
    <article class="card card-visual"><img class="card-icon" src="images/school.svg" width="64" height="64" alt=""><h3>تنظيم حسب الصف</h3><p>تصفح سهل من الصف الأول حتى السادس بمستوى لغوي يناسب كل مرحلة.</p></article>
    <article class="card card-visual"><img class="card-icon" src="images/write.svg" width="64" height="64" alt=""><h3>جاهز لمحركات البحث</h3><p>عناوين ووصف وبيانات منظمة وخريطة موقع وrobots لتسهيل الظهور في جوجل.</p></article>
  </div>
</section>
"""
    write(
        page_dir / "index.html",
        layout(
            page_dir,
            f"{SITE['name']} | تعليم اللغة العربية للصفوف ١–٦",
            SITE["description"],
            body,
            canonical_path="/index.html",
            json_ld={
                "@type": "WebSite",
                "name": SITE["name"],
                "description": SITE["description"],
                "inLanguage": "ar",
            },
        ),
    )

    # grades hub
    body_g = f"""
<section class="article">
  <h1>الصفوف الدراسية</h1>
  <p>اختر الصف للوصول إلى قطع الفهم المقروء ودروس القواعد.</p>
  <div class="grid">{cards}</div>
</section>
"""
    write(
        page_dir / "grades.html",
        layout(
            page_dir,
            f"الصفوف ١–٦ | {SITE['name']}",
            "فهرس صفوف تعليم اللغة العربية من الأول إلى السادس مع روابط الفهم المقروء والقواعد.",
            body_g,
            canonical_path="/grades.html",
            breadcrumbs=[("الرئيسية", "index.html"), ("الصفوف", "")],
        ),
    )

    about = f"""
<article class="article">
  <h1>عن الموقع</h1>
  <p><strong>{esc(SITE['name'])}</strong> موقع تعليمي ثابت يقدّم مواد لغة عربية للمرحلة الابتدائية (الصفوف ١–٦).</p>
  <h2>مبادئ التصميم</h2>
  <ul>
    <li>صفحات HTML ثابتة مع ملفات CSS وJS محلية.</li>
    <li>بدون قاعدة بيانات.</li>
    <li>تنزيل القطع يتم محليًا من المتصفح كملف HTML.</li>
    <li>تهيئة SEO: عناوين، وصف، canonical، بيانات JSON-LD، sitemap.xml وrobots.txt.</li>
  </ul>
  <h2>الاشتراك والدفع</h2>
  <p>طريقة الدفع الوحيدة: تحويل/دفع <strong>PayPal</strong> إلى <strong>{PAYPAL_EMAIL}</strong>. بعد الدفع تُرسل كلمة مرور واحدة بالبريد لفتح المحتوى المدفوع. لا توجد قاعدة بيانات للحسابات.</p>
  <h2>الإعلانات</h2>
  <p>قد يعرض الموقع إعلانات عبر Google AdSense على الصفحات المجانية. الإعلانات لا تظهر عند الطباعة أو حفظ PDF.</p>
  <h2>لمن هذا الموقع؟</h2>
  <p>للمعلمين وأولياء الأمور والطلاب الذين يحتاجون تمارين فهم مقروء وقواعد جاهزة للطباعة أو الاستخدام دون اتصال بعد التنزيل.</p>
</article>
"""
    write(
        page_dir / "about.html",
        layout(
            page_dir,
            f"عن الموقع | {SITE['name']}",
            f"تعرّف على {SITE['name']}: موقع HTML ثابت لتعليم العربية للصفوف ١–٦.",
            about,
            canonical_path="/about.html",
            breadcrumbs=[("الرئيسية", "index.html"), ("عن الموقع", "")],
        ),
    )

    pay_url = paypal_pay_url()
    pricing = f"""
<article class="article">
  <h1>الاشتراك — دفع PayPal فقط</h1>
  <p>افتح كل قطع الفهم المقروء المدفوعة (٤٠ قطعة إضافية لكل صف) بكلمة مرور واحدة تُرسل إلى بريدك بعد التحويل.</p>
  <div class="price-box">
    <p class="price-amount">{PAYPAL_AMOUNT} {PAYPAL_CURRENCY}</p>
    <p>دفعة واحدة عبر PayPal إلى: <strong>{PAYPAL_EMAIL}</strong></p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="{esc(pay_url)}" rel="noopener">ادفع الآن عبر PayPal</a>
      <a class="btn btn-secondary" href="request-access.html">دفعت بالفعل — أرسلوا لي كلمة المرور</a>
      <a class="btn btn-accent" href="unlock.html">فتح المحتوى بكلمة المرور</a>
    </div>
  </div>
  <h2>خطوات الاشتراك</h2>
  <ol>
    <li>ادفع عبر زر PayPal أعلاه (أو حوّل يدويًا إلى {PAYPAL_EMAIL}).</li>
    <li>احفظ رقم العملية من PayPal.</li>
    <li>افتح صفحة <a href="request-access.html">طلب كلمة المرور</a> وأرسل بريدك + رقم العملية.</li>
    <li>نرسل لك كلمة المرور بالبريد من ملف محلي واحد (بدون قاعدة بيانات).</li>
    <li>أدخل الكلمة في <a href="unlock.html">صفحة الفتح</a>.</li>
  </ol>
  <p class="print-hint">ملاحظة: لا توجد طرق دفع أخرى حاليًا غير PayPal.</p>
</article>
"""
    write(
        page_dir / "pricing.html",
        layout(
            page_dir,
            f"الاشتراك ودفع PayPal | {SITE['name']}",
            f"اشترك في تعليم العربية عبر PayPal فقط على {PAYPAL_EMAIL} واستلم كلمة المرور بالبريد.",
            pricing,
            canonical_path="/pricing.html",
            breadcrumbs=[("الرئيسية", "index.html"), ("الاشتراك", "")],
        ),
    )

    unlock_page = f"""
<article class="article">
  <h1>فتح المحتوى المدفوع</h1>
  <p>أدخل كلمة المرور التي وصلتك بالبريد بعد تحويل PayPal.</p>
  <form id="unlock-form" class="unlock-form" data-next="grades.html">
    <label for="unlock-password">كلمة المرور</label>
    <input id="unlock-password" name="password" type="password" required autocomplete="current-password" placeholder="كلمة المرور">
    <button type="submit" class="btn btn-primary">فتح المحتوى</button>
    <p id="unlock-message" class="form-msg" role="status"></p>
  </form>
  <p>ليس لديك كلمة مرور؟ <a href="pricing.html">ادفع عبر PayPal</a> ثم <a href="request-access.html">اطلب إرسالها لبريدك</a>.</p>
  <p><button type="button" class="btn btn-secondary" data-logout-premium>نسيان الفتح على هذا المتصفح</button></p>
</article>
"""
    write(
        page_dir / "unlock.html",
        layout(
            page_dir,
            f"فتح المحتوى | {SITE['name']}",
            "أدخل كلمة مرور الاشتراك لفتح قطع الفهم المقروء المدفوعة.",
            unlock_page,
            canonical_path="/unlock.html",
            breadcrumbs=[("الرئيسية", "index.html"), ("فتح المحتوى", "")],
        ),
    )

    request_page = f"""
<article class="article">
  <h1>طلب كلمة المرور بعد دفع PayPal</h1>
  <p>بعد إتمام التحويل إلى <strong>{PAYPAL_EMAIL}</strong> املأ النموذج. سيُفتح برنامج البريد لديك لإرسال الطلب إلينا، ثم نرسل كلمة المرور إلى بريدك.</p>
  <form id="access-request-form" class="unlock-form">
    <label for="req-name">الاسم</label>
    <input id="req-name" name="name" type="text" required placeholder="اسمك">
    <label for="req-email">بريدك لاستلام كلمة المرور</label>
    <input id="req-email" name="email" type="email" required placeholder="you@email.com">
    <label for="req-txn">رقم عملية PayPal أو ملاحظة التحويل</label>
    <input id="req-txn" name="txn" type="text" required placeholder="مثال: رقم العملية">
    <button type="submit" class="btn btn-primary">إرسال الطلب بالبريد</button>
  </form>
  <p class="print-hint">للمشرف: بعد استلام الطلب شغّل <code>python3 scripts/send_member_password.py user@email.com</code> لإرسال الكلمة من <code>secrets/member-password.txt</code>.</p>
</article>
"""
    write(
        page_dir / "request-access.html",
        layout(
            page_dir,
            f"طلب كلمة المرور | {SITE['name']}",
            "اطلب إرسال كلمة مرور الاشتراك بالبريد بعد تحويل PayPal.",
            request_page,
            canonical_path="/request-access.html",
            breadcrumbs=[("الرئيسية", "index.html"), ("طلب كلمة المرور", "")],
        ),
    )


def build_sitemap_files(pages: list[str]) -> None:
    # HTML sitemap
    links = "".join(f'<li><a href="{esc(p.lstrip("/"))}">{esc(p)}</a></li>' for p in pages)
    body = f"""
<article class="article">
  <h1>خريطة الموقع</h1>
  <p>قائمة بكل الصفحات لتسهيل التصفح والفهرسة.</p>
  <ul class="list-links">{links}</ul>
</article>
"""
    write(
        ROOT / "sitemap.html",
        layout(
            ROOT,
            f"خريطة الموقع | {SITE['name']}",
            "خريطة HTML لكل صفحات موقع تعليم العربية.",
            body,
            canonical_path="/sitemap.html",
            breadcrumbs=[("الرئيسية", "index.html"), ("خريطة الموقع", "")],
        ),
    )

    urls = "\n".join(
        f"""  <url>
    <loc>{abs_url(path if path.startswith('/') else '/' + path)}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>{'1.0' if path in ('/index.html', 'index.html') else '0.7'}</priority>
  </url>"""
        for path in pages
    )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
"""
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        f"""User-agent: *
Allow: /

Sitemap: {SITE_BASE_URL}/sitemap.xml
""",
        encoding="utf-8",
    )


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    all_pages: list[str] = []

    build_home_and_static()
    all_pages.extend(
        [
            "/index.html",
            "/grades.html",
            "/about.html",
            "/pricing.html",
            "/unlock.html",
            "/request-access.html",
            "/sitemap.html",
        ]
    )

    build_grade_indexes()
    for grade in GRADES:
        all_pages.append(f"/grades/{grade}/index.html")
        all_pages.append(f"/grades/{grade}/qiraa/index.html")
        all_pages.append(f"/grades/{grade}/qawaid/index.html")
        for p in PASSAGES[grade]:
            build_passage_page(grade, p)
            all_pages.append(f"/grades/{grade}/qiraa/{p['slug']}.html")
        for t in GRAMMAR[grade]:
            build_grammar_page(grade, t)
            all_pages.append(f"/grades/{grade}/qawaid/{t['slug']}.html")

    build_sitemap_files(all_pages)

    # إحصاء
    html_files = list(ROOT.rglob("*.html"))
    print(f"Generated {len(html_files)} HTML pages under {ROOT}")
    print(f"Passages: {sum(len(PASSAGES[g]) for g in GRADES)}")
    print(f"Grammar topics: {sum(len(GRAMMAR[g]) for g in GRADES)}")


if __name__ == "__main__":
    main()
