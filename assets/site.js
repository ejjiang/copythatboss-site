(function () {
  var CONFIG = {
    posthogKey: "phc_BDiukr554KLoEUPnKzvaWYF6NiRPg7zTxYoovMZffod2",
    posthogHost: "https://us.i.posthog.com"
  };

  // ---------- analytics ----------
  if (CONFIG.posthogKey) {
    !function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],u.toString=function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e},u.people.toString=function(){return u.toString(1)+".people (stub)"},o="init capture register register_once unregister identify alias set_config reset opt_in_capturing opt_out_capturing has_opted_out_capturing get_distinct_id get_property".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);
    posthog.init(CONFIG.posthogKey, { api_host: CONFIG.posthogHost, person_profiles: "identified_only" });
    posthog.register({ site_page: location.pathname });
    window.track = function (name, props) { posthog.capture(name, props || {}); };
  } else {
    window.track = function () {};
  }

  function setIf(name, on) {
    document.querySelectorAll('[data-if="' + name + '"]').forEach(function (el) {
      el.style.display = on ? "contents" : "none";
    });
  }

  // ---------- demo thread (loops) ----------
  var thread = window.DEMO_THREAD || [];
  var box = document.getElementById("thread");

  function frames() {
    var out = [];
    thread.forEach(function (c, i) {
      if (c.divider) { out.push({ upto: i, ms: 1800 }); return; }
      if (c.you) { out.push({ upto: i - 1, compose: i, ms: 2800 }); out.push({ upto: i, ms: 2000 }); return; }
      var len = c.rows ? (c.title + c.rows.join(" ")).length : c.text.length;
      out.push({ upto: i - 1, typing: true, ms: 1500 });
      out.push({ upto: i, ms: Math.min(7000, 1600 + len * 38) });
    });
    out.push({ upto: thread.length - 1, ms: 6000 });
    return out;
  }

  function bubble(c) {
    var el;
    if (c.typing) {
      el = document.createElement("div");
      el.className = "it";
      el.style.cssText = "display: flex; gap: 4px; padding: 13px 14px";
      for (var d = 0; d < 3; d++) {
        var dot = document.createElement("span");
        dot.className = "dot";
        dot.style.animationDelay = (d * 0.2) + "s";
        el.appendChild(dot);
      }
    } else if (c.delivered) {
      el = document.createElement("div");
      el.style.cssText = "align-self: flex-end; font-size: 11px; color: #8E8E93; margin-top: -2px";
      el.textContent = "Delivered";
    } else if (c.divider) {
      el = document.createElement("p");
      el.className = "meta";
      el.style.margin = "10px 0 4px";
      el.textContent = c.text;
    } else if (c.card) {
      el = document.createElement("div");
      el.className = "it";
      el.style.maxWidth = "86%";
      [c.title].concat(c.rows).forEach(function (line) {
        var s = document.createElement("span");
        s.style.display = "block";
        s.textContent = line;
        el.appendChild(s);
      });
    } else {
      el = document.createElement("div");
      el.className = c.you ? "me" : "it";
      el.textContent = c.text;
    }
    return el;
  }

  if (box && thread.length) {
    var fr = frames();
    var shown = [];
    var composeEl = document.querySelector('[data-bind="composeText"]');
    var timer = null, step = 0, started = false;

    function render(f) {
      var want = [];
      for (var i = 0; i <= f.upto; i++) want.push({ key: "m" + i, c: thread[i] });
      if (f.typing) want.push({ key: "typing", c: { typing: true } });
      else if (f.compose == null && f.upto >= 0 && thread[f.upto].you) want.push({ key: "delivered", c: { delivered: true } });

      var keep = 0;
      while (keep < shown.length && keep < want.length && shown[keep] === want[keep].key) keep++;
      while (box.children.length > keep) box.removeChild(box.lastChild);
      shown = shown.slice(0, keep);
      for (var j = keep; j < want.length; j++) {
        box.appendChild(bubble(want[j].c));
        shown.push(want[j].key);
      }

      var composing = f.compose != null;
      setIf("composing", composing);
      setIf("composeIdle", !composing);
      if (composeEl) composeEl.textContent = composing ? thread[f.compose].text : "";
    }

    function tick() {
      render(fr[step]);
      timer = setTimeout(function () {
        step = (step + 1) % fr.length;
        if (step === 0) { while (box.firstChild) box.removeChild(box.firstChild); shown = []; }
        tick();
      }, fr[step].ms);
    }

    var phone = box.closest(".phone") || box.parentElement;
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        if (!started && entries[0].isIntersecting) { started = true; tick(); }
      }, { threshold: 0.3 }).observe(phone);
    } else {
      started = true;
      tick();
    }
  }

  // ---------- "Get access" phone form ----------
  var role = location.pathname.indexOf("real-estate-tc") > -1 ? "tc" : (location.pathname.indexOf("real-estate-isa") > -1 ? "isa" : null);

  function normalizePhone(v) {
    var d = String(v || "").replace(/\D/g, "");
    if (d.length === 11 && d.charAt(0) === "1") d = d.slice(1);
    return /^[2-9]\d{2}[2-9]\d{6}$/.test(d) ? "+1" + d : null;
  }

  document.querySelectorAll('[data-action="navTry"]').forEach(function (a) {
    a.addEventListener("click", function (e) {
      var t = document.getElementById("try");
      if (!t) return;
      e.preventDefault();
      window.track("get_access_nav_clicked", { role: role });
      t.scrollIntoView({ behavior: "smooth", block: "center" });
      var input = document.getElementById("phone");
      if (input && !input.closest("[hidden]")) setTimeout(function () { input.focus({ preventScroll: true }); }, 400);
    });
  });

  document.querySelectorAll("form[data-access]").forEach(function (form) {
    var input = form.querySelector('input[type="tel"]');
    var err = form.querySelector("[data-err]");
    var joined = form.parentNode.querySelector("[data-joined]");
    input.addEventListener("input", function () { input.removeAttribute("aria-invalid"); err.hidden = true; });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var phone = normalizePhone(input.value);
      if (!phone) {
        input.setAttribute("aria-invalid", "true");
        err.hidden = false;
        input.focus();
        return;
      }
      var r = form.getAttribute("data-access") || role;
      if (window.posthog && posthog.identify) posthog.identify(phone, { phone: phone, signup_role: r });
      window.track("access_requested", { role: r, phone: phone });
      form.hidden = true;
      if (joined) joined.hidden = false;
    });
  });

  document.querySelectorAll('[data-action="checkout"]').forEach(function (a) {
    a.addEventListener("click", function () {
      window.track("checkout_clicked", { role: role, page: location.pathname });
    });
  });

  document.querySelectorAll('a[href="/real-estate-isa/"], a[href="/real-estate-tc/"]').forEach(function (a) {
    a.addEventListener("click", function () {
      window.track("role_link_clicked", { role: a.getAttribute("href").indexOf("isa") > -1 ? "isa" : "tc", from: location.pathname });
    });
  });
})();
