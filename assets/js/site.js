/* Piggy Dipper Cake Pops: small helpers (no cookies, no tracking). */
(function () {
  "use strict";
  document.documentElement.classList.remove("no-js");
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // Year in the footer
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // Mobile menu
  var nav = $("#mainNav"), mb = $("#menuBtn");
  if (nav && mb) {
    mb.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      mb.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { nav.classList.remove("open"); mb.setAttribute("aria-expanded", "false"); mb.focus(); }
    });
  }

  // Forms: send to Formspree, show the result on the page
  var ENDPOINT = window.PD_FORM_ENDPOINT || "";
  $$("form[data-form]").forEach(function (form) {
    var status = $(".form-status", form), button = $("button[type=submit]", form);
    function say(text, ok) { if (status) { status.textContent = text; status.className = "form-status " + (ok ? "ok" : "err"); } }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      if (!ENDPOINT) { say("This form is being set up. Please call or text (501) 276-0212 for now.", false); return; }
      var data = new FormData(form);
      var name = data.get("name") || "";
      data.append("_subject", form.getAttribute("data-form") + (name ? " from " + name : ""));
      button.disabled = true;
      say("Sending…", true);
      fetch(ENDPOINT, { method: "POST", body: data, headers: { Accept: "application/json" } })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset();
          say(form.getAttribute("data-form") === "Pig Pen signup"
            ? "Thank you! You're on the list."
            : "Thank you! Your message is on its way to Jana, and she'll get back to you.", true);
        })
        .catch(function () { say("Sorry, that didn't send. Please try again in a minute, or call or text (501) 276-0212.", false); })
        .then(function () { button.disabled = false; });
    });
  });

  // Gallery: filters + photo viewer
  var gal = $("#gallery"), filters = $("#galFilters"), lb = $("#lightbox");
  if (gal && filters && lb) {
    var shown = [], idx = 0, lastFocus = null;
    function visible() { return $$("button", gal).filter(function (b) { return !b.hidden; }); }
    filters.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      var c = b.getAttribute("data-c");
      $$("button", filters).forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      $$("button", gal).forEach(function (t) { t.hidden = !(c === "all" || t.getAttribute("data-cat") === c); });
    });
    function show(i) {
      shown = visible(); if (!shown.length) return;
      idx = (i + shown.length) % shown.length;
      var t = shown[idx];
      $("#lbImg").src = t.getAttribute("data-full");
      $("#lbImg").alt = t.getAttribute("data-cap");
      $("#lbCap").textContent = t.getAttribute("data-cap");
    }
    function open(i) { lastFocus = document.activeElement; lb.hidden = false; show(i); $("#lbClose").focus(); }
    function close() { lb.hidden = true; if (lastFocus) lastFocus.focus(); }
    gal.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      shown = visible(); open(shown.indexOf(b));
    });
    $("#lbClose").addEventListener("click", close);
    $("#lbPrev").addEventListener("click", function () { show(idx - 1); });
    $("#lbNext").addEventListener("click", function () { show(idx + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) close(); });
    document.addEventListener("keydown", function (e) {
      if (lb.hidden) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(idx - 1);
      if (e.key === "ArrowRight") show(idx + 1);
      if (e.key === "Tab") { // keep focus inside the viewer
        var f = $$("button", lb); var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  }

  // Ingredient search
  var s = $("#ingSearch");
  if (s) {
    s.addEventListener("input", function () {
      var q = s.value.trim().toLowerCase();
      $$("#ingWrap details.acc").forEach(function (d) {
        var hit = !q || d.textContent.toLowerCase().indexOf(q) > -1;
        d.hidden = !hit; d.open = !!q && hit;
      });
    });
  }
})();
