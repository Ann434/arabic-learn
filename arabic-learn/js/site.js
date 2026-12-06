/* وظائف محلية: تنزيل القطعة وطباعة/PDF وإظهار الإجابات — بدون خادم أو روابط خارجية */
(function () {
  "use strict";

  function ready(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  ready(function () {
    document.querySelectorAll("[data-toggle-answers]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var targetId = btn.getAttribute("data-toggle-answers");
        var panel = document.getElementById(targetId);
        if (!panel) return;
        var open = panel.hasAttribute("hidden");
        if (open) {
          panel.removeAttribute("hidden");
          btn.textContent = "إخفاء الإجابات النموذجية";
          btn.setAttribute("aria-expanded", "true");
        } else {
          panel.setAttribute("hidden", "");
          btn.textContent = "إظهار الإجابات النموذجية";
          btn.setAttribute("aria-expanded", "false");
        }
      });
    });

    document.querySelectorAll("[data-print]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        printPage(btn);
      });
    });

    document.querySelectorAll("[data-download]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var sourceId = btn.getAttribute("data-download");
        var source = document.getElementById(sourceId);
        if (!source) return;
        var title = btn.getAttribute("data-filename") || "قطعة-فهم-مقروء";
        var html =
          "<!DOCTYPE html>\n<html lang=\"ar\" dir=\"rtl\">\n<head>\n<meta charset=\"utf-8\">\n<title>" +
          escapeHtml(title) +
          "</title>\n<style>body{font-family:Tahoma,sans-serif;line-height:1.9;padding:1.5rem;max-width:800px;margin:auto}h1{color:#0a5c52}.passage{background:#f5f5f5;padding:1rem;border-right:4px solid #0a5c52}li{margin:.4rem 0}.answer{background:#e8f5f1;padding:.6rem;margin-top:.4rem}@media print{.no-print{display:none!important}}</style>\n</head>\n<body>\n" +
          source.innerHTML +
          "\n</body>\n</html>";
        var blob = new Blob([html], { type: "text/html;charset=utf-8" });
        var url = URL.createObjectURL(blob);
        var a = document.createElement("a");
        a.href = url;
        a.download = title.replace(/\s+/g, "-") + ".html";
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      });
    });
  });

  function printPage(btn) {
    var withAnswers = btn.hasAttribute("data-print-answers");
    var printTitle = btn.getAttribute("data-print-title");
    var oldTitle = document.title;

    if (printTitle) {
      document.title = printTitle;
    }

    document.body.classList.add("is-printing");
    if (withAnswers) {
      document.body.classList.add("print-with-answers");
      document.querySelectorAll(".answer-panel").forEach(function (panel) {
        panel.dataset.wasHidden = panel.hasAttribute("hidden") ? "1" : "0";
        panel.removeAttribute("hidden");
      });
    } else {
      document.body.classList.remove("print-with-answers");
    }

    var cleaned = false;
    function cleanup() {
      if (cleaned) return;
      cleaned = true;
      document.title = oldTitle;
      document.body.classList.remove("is-printing", "print-with-answers");
      document.querySelectorAll(".answer-panel").forEach(function (panel) {
        if (panel.dataset.wasHidden === "1") {
          panel.setAttribute("hidden", "");
        }
        delete panel.dataset.wasHidden;
      });
      window.removeEventListener("afterprint", cleanup);
    }

    window.addEventListener("afterprint", cleanup);
    window.print();
    // بعض المتصفحات لا تطلق afterprint بشكل موثوق
    setTimeout(cleanup, 1500);
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
})();
