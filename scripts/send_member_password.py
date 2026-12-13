# -*- coding: utf-8 -*-
"""
إرسال كلمة المرور الوحيدة من secrets/member-password.txt بالبريد
بعد استلام تحويل PayPal.

الاستخدام:
  python3 scripts/send_member_password.py customer@example.com

اختياري عبر البيئة:
  SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_FROM
إن لم تُضبط SMTP، يطبع نص الرسالة لنسخها يدويًا.
"""
from __future__ import annotations

import os
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PASSWORD_FILE = ROOT / "secrets" / "member-password.txt"
PAYPAL = "anas@zmnsoft.net"
SITE = os.environ.get("SITE_BASE_URL", "https://arabic-learn.onrender.com").rstrip("/")


def load_password() -> str:
    if not PASSWORD_FILE.exists():
        raise SystemExit(f"Missing {PASSWORD_FILE} — انسخ member-password.txt.example")
    pw = PASSWORD_FILE.read_text(encoding="utf-8").strip().splitlines()[0].strip()
    if not pw:
        raise SystemExit("password file empty")
    return pw


def build_body(password: str) -> str:
    return f"""مرحبًا،

شكرًا لتحويلك عبر PayPal إلى {PAYPAL}.

كلمة مرور فتح المحتوى المدفوع في موقع تعليم العربية:

{password}

طريقة الاستخدام:
1) افتح: {SITE}/unlock.html
2) أدخل كلمة المرور أعلاه
3) سيُفتح المحتوى المدفوع على متصفحك

ملاحظات:
- كلمة المرور واحدة ومشتركة للمشتركين.
- لا تشاركها علنًا.
- صفحة الأسعار: {SITE}/pricing.html

مع التحية
تعليم العربية
"""


def send_email(to_email: str, password: str) -> None:
    subject = "كلمة مرور اشتراك تعليم العربية"
    body = build_body(password)
    host = os.environ.get("SMTP_HOST", "").strip()
    if not host:
        print("--- انسخ الرسالة التالية وأرسلها يدويًا ---")
        print("To:", to_email)
        print("Subject:", subject)
        print(body)
        return

    port = int(os.environ.get("SMTP_PORT", "587"))
    user = os.environ.get("SMTP_USER", "")
    password_smtp = os.environ.get("SMTP_PASS", "")
    from_addr = os.environ.get("SMTP_FROM", user or PAYPAL)

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = to_email
    msg.set_content(body)

    with smtplib.SMTP(host, port) as smtp:
        smtp.starttls()
        if user:
            smtp.login(user, password_smtp)
        smtp.send_message(msg)
    print("Sent to", to_email)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python3 scripts/send_member_password.py email@example.com")
    to_email = sys.argv[1].strip()
    pw = load_password()
    send_email(to_email, pw)


if __name__ == "__main__":
    main()
