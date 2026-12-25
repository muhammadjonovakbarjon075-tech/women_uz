// Small progressive enhancements. Every page works without JavaScript.
(function () {
  // Mobile menu
  var toggle = document.querySelector("[data-menu-toggle]");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Theme toggle: light <-> dark, remembered per device
  var themeBtn = document.querySelector("[data-theme-toggle]");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var d = document.documentElement;
      var current = d.getAttribute("data-theme") ||
        (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
      var next = current === "dark" ? "light" : "dark";
      d.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) { /* ignore */ }
    });
  }

  // District list follows the chosen region (the server renders the same list after submit without JS)
  var placeData = document.getElementById("districts-data");
  if (placeData) {
    var districtsByRegion = {};
    try { districtsByRegion = JSON.parse(placeData.textContent) || {}; } catch (e) { /* ignore */ }
    document.querySelectorAll("[data-place-picker]").forEach(function (form) {
      var ids = form.getAttribute("data-place-picker").split(" ");
      var region = document.getElementById(ids[0]);
      var district = document.getElementById(ids[1]);
      if (!region || !district) return;
      region.addEventListener("change", function () {
        var empty = district.options.length ? district.options[0].cloneNode(true) : null;
        district.innerHTML = "";
        if (empty && empty.value === "") district.appendChild(empty);
        (districtsByRegion[region.value] || []).forEach(function (name) {
          var opt = document.createElement("option");
          opt.value = name;
          opt.textContent = name;
          district.appendChild(opt);
        });
        district.value = "";
      });
    });
  }

  // Progress bars: widths come from data-pct (inline styles are blocked by our CSP)
  document.querySelectorAll("[data-pct]").forEach(function (el) {
    var pct = Math.max(0, Math.min(100, parseInt(el.getAttribute("data-pct"), 10) || 0));
    el.style.width = pct + "%";
  });

  // Gentle scroll reveal. Content stays visible without JS or with "reduce motion".
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!calm && "IntersectionObserver" in window) {
    var targets = document.querySelectorAll(
      "main .swatches > li, main .home-panel, main .how, main .module-grid > li, " +
      "main .craft-card, main .guide-list > li, main .order-list > li, main .hotlines, main .guide-banner, main .supplies-box"
    );
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    targets.forEach(function (el) {
      var sibs = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
      el.style.setProperty("--reveal-delay", Math.min(sibs, 6) * 0.06 + "s");
      el.classList.add("reveal");
      io.observe(el);
    });
  }

  // YouTube facade: load the real player only when the user taps play
  document.querySelectorAll(".video[data-video]").forEach(function (box) {
    var link = box.querySelector(".video-facade");
    if (!link) return;
    link.addEventListener("click", function (e) {
      e.preventDefault();
      var id = box.getAttribute("data-video");
      if (!/^[A-Za-z0-9_-]{11}$/.test(id)) return;
      var iframe = document.createElement("iframe");
      // captions on by default (shown when the video has them), in the page language
      var lang = document.documentElement.lang === "ru" ? "ru" : "uz";
      iframe.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0&cc_load_policy=1&cc_lang_pref=" + lang + "&hl=" + lang;
      iframe.title = box.getAttribute("data-title") || "YouTube";
      iframe.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen";
      iframe.allowFullscreen = true;
      iframe.referrerPolicy = "strict-origin-when-cross-origin";
      box.replaceChildren(iframe);
    });
  });

  // Tikuv studiyasi: load the 3D viewer (three.js, ~670 KB) only when asked - saves data on slow internet
  var load3d = document.querySelector("[data-load3d]");
  if (load3d) {
    load3d.addEventListener("click", function () {
      load3d.disabled = true;
      load3d.textContent = "…";
      import("/static/js/studio3d.js").catch(function () {
        var box = document.querySelector("[data-studio3d]");
        if (box) box.textContent = box.getAttribute("data-fallback") || "3D";
      });
    });
  }

  // Ask before irreversible admin actions (works without JS too: then the form just submits)
  document.querySelectorAll("form[data-confirm]").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      if (!window.confirm(f.getAttribute("data-confirm"))) e.preventDefault();
    });
  });

  // Slow forms (AI photo analysis): show that work is in progress and block a second click
  document.querySelectorAll("form[data-busy-text]").forEach(function (f) {
    f.addEventListener("submit", function () {
      var btn = f.querySelector('button[type="submit"]');
      if (!btn || btn.disabled) return;
      setTimeout(function () { btn.disabled = true; btn.textContent = f.getAttribute("data-busy-text"); }, 0);
    });
  });

  // On logout, ask the service worker to forget cached pages
  document.querySelectorAll('form[action$="/kirish/chiqish"]').forEach(function (f) {
    f.addEventListener("submit", function () {
      if (navigator.serviceWorker && navigator.serviceWorker.controller) navigator.serviceWorker.controller.postMessage("logout");
    });
  });

  // PWA: register the service worker (served from /sw.js so it covers the whole site)
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("/sw.js").catch(function () { /* offline support is optional */ });
    });
  }
})();
