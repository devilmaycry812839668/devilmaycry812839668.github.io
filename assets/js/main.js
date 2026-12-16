/* 主题切换 + 章节高亮 + 年份 */
(function () {
  "use strict";

  var root = document.documentElement;
  var STORAGE_KEY = "gj-site-theme";

  function stored() {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch (e) {
      return null;
    }
  }

  function apply(theme) {
    if (theme === "dark") {
      root.setAttribute("data-theme", "dark");
    } else {
      root.removeAttribute("data-theme");
    }
    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch (e) {
      /* 隐私模式下忽略 */
    }
  }

  var saved = stored();
  if (saved === "dark" || saved === "light") {
    apply(saved);
  } else if (
    window.matchMedia &&
    window.matchMedia("(prefers-color-scheme: dark)").matches
  ) {
    root.setAttribute("data-theme", "dark");
  }

  document.addEventListener("DOMContentLoaded", function () {
    var toggle = document.querySelector(".theme-toggle");
    if (toggle) {
      toggle.addEventListener("click", function () {
        var isDark = root.getAttribute("data-theme") === "dark";
        apply(isDark ? "light" : "dark");
        toggle.setAttribute(
          "aria-label",
          isDark ? "切换到深色模式" : "切换到浅色模式"
        );
      });
    }

    /* 页内章节滚动高亮 */
    var links = Array.prototype.slice.call(
      document.querySelectorAll('.side-nav a[href^="#"]')
    );
    var sections = links
      .map(function (link) {
        var id = link.getAttribute("href").slice(1);
        var el = document.getElementById(id);
        return el ? { link: link, el: el } : null;
      })
      .filter(Boolean);

    if (sections.length && "IntersectionObserver" in window) {
      var observer = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (!entry.isIntersecting) return;
            sections.forEach(function (item) {
              item.link.classList.toggle("is-active", item.el === entry.target);
            });
          });
        },
        { rootMargin: "-15% 0px -70% 0px", threshold: 0 }
      );
      sections.forEach(function (item) {
        observer.observe(item.el);
      });
    }

    /* 年份 */
    document.querySelectorAll("[data-year]").forEach(function (el) {
      el.textContent = String(new Date().getFullYear());
    });
  });
})();
