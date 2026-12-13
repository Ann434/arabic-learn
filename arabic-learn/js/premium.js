/* قفل Freemium بدون قاعدة بيانات — كلمة مرور واحدة مشتركة */
(function () {
  "use strict";

  var STORAGE_KEY = "arabic_premium_unlock_v1";

  function ready(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  function expectedHash() {
    return (window.ARABIC_PREMIUM && window.ARABIC_PREMIUM.passwordHash) || "";
  }

  function isUnlocked() {
    try {
      return localStorage.getItem(STORAGE_KEY) === expectedHash() && !!expectedHash();
    } catch (e) {
      return false;
    }
  }

  async function sha256Hex(text) {
    var data = new TextEncoder().encode(text);
    var buf = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(buf))
      .map(function (b) {
        return b.toString(16).padStart(2, "0");
      })
      .join("");
  }

  async function tryUnlock(password) {
    var hash = await sha256Hex(String(password || "").trim());
    if (hash === expectedHash()) {
      localStorage.setItem(STORAGE_KEY, hash);
      return true;
    }
    return false;
  }

  function lockPremiumPage() {
    if (!document.body || !document.body.classList.contains("premium-locked")) return;
    if (isUnlocked()) {
      document.body.classList.remove("premium-locked");
      document.body.classList.add("premium-open");
      var gate = document.getElementById("premium-gate");
      if (gate) gate.hidden = true;
      var content = document.getElementById("premium-content");
      if (content) content.hidden = false;
      return;
    }
    var content = document.getElementById("premium-content");
    if (content) content.hidden = true;
    var gate = document.getElementById("premium-gate");
    if (gate) gate.hidden = false;
  }

  ready(function () {
    lockPremiumPage();

    var form = document.getElementById("unlock-form");
    if (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var input = document.getElementById("unlock-password");
        var msg = document.getElementById("unlock-message");
        tryUnlock(input && input.value).then(function (ok) {
          if (ok) {
            if (msg) {
              msg.textContent = "تم فتح المحتوى المدفوع على هذا المتصفح.";
              msg.className = "form-msg ok";
            }
            var next = form.getAttribute("data-next") || "grades.html";
            setTimeout(function () {
              window.location.href = next;
            }, 700);
          } else {
            if (msg) {
              msg.textContent = "كلمة المرور غير صحيحة.";
              msg.className = "form-msg err";
            }
          }
        });
      });
    }

    var req = document.getElementById("access-request-form");
    if (req) {
      req.addEventListener("submit", function (e) {
        e.preventDefault();
        var email = (document.getElementById("req-email") || {}).value || "";
        var txn = (document.getElementById("req-txn") || {}).value || "";
        var name = (document.getElementById("req-name") || {}).value || "";
        var to = (window.ARABIC_PREMIUM && window.ARABIC_PREMIUM.paypalEmail) || "anas@zmnsoft.net";
        var subject = encodeURIComponent("طلب كلمة مرور بعد تحويل PayPal — تعليم العربية");
        var body = encodeURIComponent(
          "طلب إرسال كلمة مرور الاشتراك\n\n" +
            "الاسم: " +
            name +
            "\n" +
            "بريد المستلم لكلمة المرور: " +
            email +
            "\n" +
            "رقم عملية PayPal / ملاحظة التحويل: " +
            txn +
            "\n\n" +
            "تم التحويل إلى: " +
            to +
            "\n" +
            "المرجو إرسال كلمة المرور من ملف secrets/member-password.txt إلى البريد أعلاه.\n"
        );
        window.location.href = "mailto:" + to + "?subject=" + subject + "&body=" + body;
      });
    }

    document.querySelectorAll("[data-logout-premium]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        localStorage.removeItem(STORAGE_KEY);
        window.location.reload();
      });
    });
  });

  window.ArabicPremium = {
    isUnlocked: isUnlocked,
    tryUnlock: tryUnlock,
  };
})();
