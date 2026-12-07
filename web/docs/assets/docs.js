/* sherpa-article-to-video docs. Theme, mobile nav, copy buttons, contents rail, search. */
(function () {
  "use strict";

  /* ---- theme ---- */
  var root = document.documentElement;
  function readTheme() {
    try { return localStorage.getItem("sav-docs-theme"); } catch (e) { return null; }
  }
  function writeTheme(v) {
    try { localStorage.setItem("sav-docs-theme", v); } catch (e) { /* storage blocked */ }
  }
  var saved = readTheme();
  if (saved === "dark" || saved === "light") root.setAttribute("data-theme", saved);
  else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
    root.setAttribute("data-theme", "dark");
  }
  function label() {
    var b = document.getElementById("theme");
    if (b) {
      var dark = root.getAttribute("data-theme") === "dark";
      b.textContent = dark ? "Light" : "Dark";
      b.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
    }
  }
  document.addEventListener("click", function (e) {
    if (e.target && e.target.id === "theme") {
      root.setAttribute("data-theme", root.getAttribute("data-theme") === "dark" ? "light" : "dark");
      writeTheme(root.getAttribute("data-theme"));
      label();
    }
  });

  /* ---- mobile nav ---- */
  function closeNav() {
    var s = document.querySelector(".side"), m = document.getElementById("menu");
    if (s) s.classList.remove("open");
    if (m) m.setAttribute("aria-expanded", "false");
  }
  document.addEventListener("click", function (e) {
    var m = document.getElementById("menu");
    if (e.target && e.target.id === "menu") {
      var s = document.querySelector(".side");
      var open = s.classList.toggle("open");
      m.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) { var i = document.getElementById("q"); if (i) i.focus(); }
      return;
    }
    var s2 = document.querySelector(".side");
    if (s2 && s2.classList.contains("open") && !s2.contains(e.target) && e.target.id !== "menu") closeNav();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { closeNav(); var r = document.getElementById("res"); if (r) r.innerHTML = ""; }
    if (e.key === "/" && !/^(INPUT|TEXTAREA)$/.test((e.target.tagName || ""))) {
      var i = document.getElementById("q");
      if (i) { e.preventDefault(); i.focus(); i.select(); }
    }
  });

  /* ---- copy buttons ---- */
  document.querySelectorAll("pre").forEach(function (pre) {
    var wrap = document.createElement("div");
    wrap.className = "cw";
    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(pre);
    var b = document.createElement("button");
    b.type = "button"; b.className = "cp"; b.textContent = "Copy";
    b.setAttribute("aria-label", "Copy this code block");
    b.addEventListener("click", function () {
      var txt = pre.innerText;
      function done() { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 1400); }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(done, function () { b.textContent = "Press Ctrl+C"; });
      } else {
        var ta = document.createElement("textarea");
        ta.value = txt; document.body.appendChild(ta); ta.select();
        try { document.execCommand("copy"); done(); } catch (err) { b.textContent = "Press Ctrl+C"; }
        document.body.removeChild(ta);
      }
    });
    wrap.appendChild(b);
  });

  /* ---- contents rail: build from h2 and mark the one in view ---- */
  var rail = document.getElementById("rail");
  if (rail) {
    var hs = Array.prototype.slice.call(document.querySelectorAll("main h2[id]"));
    if (hs.length > 1) {
      var ul = document.createElement("ul");
      hs.forEach(function (h) {
        var li = document.createElement("li"), a = document.createElement("a");
        a.href = "#" + h.id; a.textContent = h.textContent; li.appendChild(a); ul.appendChild(li);
      });
      rail.appendChild(ul);
      var links = Array.prototype.slice.call(rail.querySelectorAll("a"));
      var mark = function () {
        var best = 0;
        hs.forEach(function (h, i) { if (h.getBoundingClientRect().top < 110) best = i; });
        links.forEach(function (a, i) { a.classList.toggle("on", i === best); });
      };
      mark();
      var tick = false;
      window.addEventListener("scroll", function () {
        if (tick) return; tick = true;
        window.requestAnimationFrame(function () { mark(); tick = false; });
      }, { passive: true });
    } else {
      rail.style.display = "none";
    }
  }

  /* ---- search over the static index in SAV_INDEX ---- */
  var input = document.getElementById("q"), res = document.getElementById("res");
  if (input && res && window.SAV_INDEX) {
    var idx = window.SAV_INDEX;
    var render = function (rows, q) {
      res.innerHTML = "";
      if (!q) return;
      if (!rows.length) {
        var d = document.createElement("li");
        d.className = "nores"; d.textContent = "No match for " + q;
        res.appendChild(d); return;
      }
      rows.slice(0, 8).forEach(function (r) {
        var li = document.createElement("li"), a = document.createElement("a");
        a.href = r.u; a.textContent = r.t;
        var s = document.createElement("span"); s.className = "p"; s.textContent = r.p;
        a.appendChild(s); li.appendChild(a); res.appendChild(li);
      });
    };
    input.addEventListener("input", function () {
      var q = input.value.trim().toLowerCase();
      if (q.length < 2) { res.innerHTML = ""; return; }
      var terms = q.split(/\s+/);
      var scored = idx.map(function (r) {
        var title = r.t.toLowerCase(), page = r.p.toLowerCase(), keys = r.k.toLowerCase();
        var score = 0, inTitle = false;
        for (var i = 0; i < terms.length; i++) {
          var t = terms[i];
          var hit = 0;
          if (title.indexOf(t) !== -1) { hit = title.indexOf(t) === 0 ? 8 : 5; inTitle = true; }
          else if (page.indexOf(t) !== -1) { hit = 2; }
          else if (keys.indexOf(t) !== -1) { hit = 1; }
          if (!hit) return { r: r, s: -1 };
          score += hit;
        }
        if (!inTitle) score -= 0.5;
        return { r: r, s: score };
      }).filter(function (x) { return x.s > 0; })
        .sort(function (a, b) { return b.s - a.s; });

      // at most two results from any one page, so a keyword match cannot flood the list
      var perPage = {}, rows = [];
      scored.forEach(function (x) {
        var k = x.r.p;
        perPage[k] = (perPage[k] || 0) + 1;
        if (perPage[k] <= 2) rows.push(x.r);
      });
      render(rows, q);
    });
    input.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { var f = res.querySelector("a"); if (f) { e.preventDefault(); f.focus(); } }
    });
  }

  label();
})();
