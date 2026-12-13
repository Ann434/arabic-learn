# -*- coding: utf-8 -*-
"""تعديلات طول إضافية لتوسيع الفرق بين الصفوف."""

_GRADE1_ENDINGS = {
    "qitati-alsaghira": "لولو صديقتي.",
    "yawm-fi-almadrasa": "أحب مدرستي.",
    "alshams-walwarda": "الصباح جميل.",
    "jaddi-alhanoun": "أنا سعيد بجدّي.",
    "almatar-aljameel": "المطر ممتع.",
    "sadiqi-ahmad": "الصداقة جميلة.",
    "fi-alhadiqa": "الحديقة واسعة.",
    "kitabi-aljadeed": "الكتاب ممتع.",
    "aliftar-alssihi": "الإفطار مهم.",
    "alam-biladi": "بلادي جميلة.",
}


def boost(PASSAGES):
    for p in PASSAGES[1]:
        ending = _GRADE1_ENDINGS.get(p["slug"])
        if ending and ending not in p["text"]:
            p["text"].append(ending)
    for p in PASSAGES[4]:
        if len(" ".join(p["text"]).split()) < 100:
            p["text"].append(
                "بعد قراءة هذا الموقف فكرت أن التعلم الحقيقي يظهر حين نربط ما نقرأ بما نعيشه في البيت والمدرسة، لا حين نحفظ الكلمات ثم ننساها."
            )
    for p in PASSAGES[5]:
        if len(" ".join(p["text"]).split()) < 140:
            p["text"].append(
                "في نهاية المطاف يتضح أن الفهم العميق يحتاج قراءة متأنية وأسئلة تتجاوز ظاهر الكلمات إلى الأسباب والنتائج وموقف الكاتب."
            )
    for p in PASSAGES[6]:
        if p["slug"] == "sabah-almadrasa":
            continue
        if len(" ".join(p["text"]).split()) < 170:
            p["text"].append(
                "بهذا يتبين أن مهارة الفهم في هذه المرحلة لم تعد البحث عن معلومة صريحة فقط، بل تفسير المقاصد، ووزن الأدلة، وربط النص بقيم الحياة اليومية والمسؤولية الشخصية."
            )
    return PASSAGES
