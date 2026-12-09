// Copy That Boss - page behavior (demo text thread + forms).
// Settings to fill in before launch:
var CONFIG = {
  // Stripe Payment Link for the $100 deposit, e.g. "https://buy.stripe.com/xxxx"
  stripeLink: "",
  // Where "Text me a demo" sends the phone number (e.g. a Formspree or webhook URL).
  demoEndpoint: ""
};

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
