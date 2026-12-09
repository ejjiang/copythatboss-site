// Copy That Boss - page behavior (demo text thread + forms).
// Settings to fill in before launch:
var CONFIG = {
  // Stripe Payment Link for the $100 deposit, e.g. "https://buy.stripe.com/xxxx"
  stripeLink: "",
  // Where "Text me a demo" sends the phone number (e.g. a Formspree or webhook URL).
  demoEndpoint: "",
  // PostHog project API key (starts with "phc_"). Tracking is off while this is empty.
  posthogKey: "phc_BDiukr554KLoEUPnKzvaWYF6NiRPg7zTxYoovMZffod2",
  posthogHost: "https://us.i.posthog.com"
};

// ---------- analytics (PostHog) ----------
(function () {
  if (!CONFIG.posthogKey) { window.track = function () {}; return; }
  !function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],u.toString=function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e},u.people.toString=function(){return u.toString(1)+".people (stub)"},o="init capture register register_once unregister identify alias set_config reset opt_in_capturing opt_out_capturing has_opted_out_capturing get_distinct_id get_property".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);
  posthog.init(CONFIG.posthogKey, { api_host: CONFIG.posthogHost, person_profiles: "identified_only" });
  posthog.register({ site_page: location.pathname });
  window.track = function (name, props) { posthog.capture(name, props || {}); };
})();

(function () {
  // ---------- demo thread ----------
  var thread = window.DEMO_THREAD || [];
  var box = document.getElementById("thread");

  function setIf(name, on) {
    document.querySelectorAll('[data-if="' + name + '"]').forEach(function (el) {
      el.style.display = on ? "contents" : "none";
    });
  }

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
      el.style.cssText = "margin: 10px 0 4px; text-align: center; font-size: 11px; color: #8E8E93";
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
    var shown = []; // keys currently on screen
    var composeEl = document.querySelector('[data-bind="composeText"]');

    function render(step) {
      var f = fr[step];
      var want = [];
      for (var i = 0; i <= f.upto; i++) want.push({ key: "m" + i, c: thread[i] });
      if (f.typing) want.push({ key: "typing", c: { typing: true } });
      else if (f.compose == null && f.upto >= 0 && thread[f.upto].you) want.push({ key: "delivered", c: { delivered: true } });

      // keep the matching prefix, rebuild the rest (so only new bubbles animate)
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

    var step = 0;
    render(step);
    (function tick() {
      setTimeout(function () {
        step = (step + 1) % fr.length;
        render(step);
        tick();
      }, fr[step].ms);
    })();
  }

  // ---------- clicks to track ----------
  document.querySelectorAll('a[href="/real-estate-isa/"], a[href="/real-estate-tc/"]').forEach(function (a) {
    a.addEventListener("click", function () {
      window.track("role_link_clicked", { role: a.getAttribute("href").indexOf("isa") > -1 ? "isa" : "tc", from: location.pathname });
    });
  });

  // ---------- forms ----------
  function phoneOf(form) {
    var input = form.querySelector('input[type="tel"]');
    return input ? input.value.trim() : "";
  }

  document.querySelectorAll('form[data-submit]').forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var kind = form.getAttribute("data-submit");
      var phone = phoneOf(form);

      if (kind === "join") {
        window.track("checkout_clicked", { page: location.pathname });
        if (CONFIG.stripeLink) {
          window.location.href = CONFIG.stripeLink;
        } else {
          setIf("notJoined", false);
          setIf("joined", true);
          var j = document.querySelector('[data-if="joined"] p');
          if (j) j.textContent = "Checkout opens soon. Check back in a day or two.";
        }
        return;
      }

      if (kind === "tryIt") {
        var done = function (msg) {
          setIf("notTried", false);
          setIf("tried", true);
          if (msg) {
            var t = document.querySelector('[data-if="tried"] p');
            if (t) t.textContent = msg;
          }
        };
        if (!phone) return;
        window.track("demo_requested", { page: location.pathname });
        if (CONFIG.demoEndpoint) {
          fetch(CONFIG.demoEndpoint, {
            method: "POST",
            headers: { "Content-Type": "application/json", "Accept": "application/json" },
            body: JSON.stringify({ phone: phone, page: location.pathname })
          }).then(function () { done(); }, function () {
            done("Something went wrong. Please try again in a minute.");
          });
        } else {
          done("Demo texts open soon. Check back in a day or two.");
        }
      }
    });
  });
})();
