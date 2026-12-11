#!/usr/bin/env python3
"""Builds the static site from the design sources in src/.

src/*.dc.html are exported from the Claude design canvas. This script turns
them into plain HTML pages that GitHub Pages can serve:

  src/home.dc.html            -> index.html
  src/real-estate-isa.dc.html -> real-estate-isa/index.html
  src/real-estate-tc.dc.html  -> real-estate-tc/index.html
  src/build-a-bot.dc.html     -> <slug>/build-a-bot/index.html, one per industry in industries.py
  src/404.dc.html             -> 404.html
  src/og-image.dc.html        -> assets/og-image.png      (needs --images)
  src/favicon.dc.html         -> favicon.ico + icon PNGs  (needs --images)

It also writes robots.txt and sitemap.xml.

Run:  python3 build.py            (pages only)
      python3 build.py --images   (pages + og image + favicons; needs Playwright)
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_NAME = "Copy that, Boss"
DOMAIN = "https://copythatboss.com"
TEXT_NUMBER = "+16504072840"

PAGES = [
    # (source, output, role or None, meta description)
    ("home.dc.html", "index.html", None,
     "AI hires for real estate agents that already know the job. Text them like a new hire."),
    ("real-estate-isa.dc.html", "real-estate-isa/index.html", "isa",
     "An AI ISA for real estate agents. Every new lead texted, qualified and booked for a tour."),
    ("real-estate-tc.dc.html", "real-estate-tc/index.html", "tc",
     "An AI TC for real estate agents. Every deal chased from contract to close."),
    ("more-leads.dc.html", "re/more-leads/index.html", "leads",
     "An AI ISA that follows up with your old real estate leads, finds who's ready and books the tour."),
    ("404.dc.html", "404.html", None,
     "This page isn't on the listing."),
]

SMS_BODY = {
    "isa": "Hey! I’d like to try the AI ISA",
    "tc": "Hey! I’d like to try the AI TC",
    "leads": "Hey! I’d like to try the AI ISA",
}

# Canvas file names -> live paths. Absolute, so 404.html works at any URL.
LINKS = {
    "qa-Main.dc.html": "/",
    "qa-real-estate-isa.dc.html": "/real-estate-isa/",
    "qa-real-estate-tc.dc.html": "/real-estate-tc/",
    "Main.dc.html": "/",
    "real-estate-isa.dc.html": "/real-estate-isa/",
    "real-estate-tc.dc.html": "/real-estate-tc/",
    "qa-buildabot.dc.html": "/re/build-a-bot/",
}

# Starting visibility for each branch; site.js takes over once loaded.
IF_DEFAULTS = {
    "notTried": True, "triedDesktop": False,
    "numNotCopied": True, "numCopied": False,
    "composeIdle": True, "composing": False,
}

# The canvas stores the team photo as a blob; the site serves it from assets/.
TEAM_PHOTO = "/assets/team.jpg"

EVERGREEN = {
    "bg": "#FAF9F6", "ink": "#14231C", "mut": "#55605A", "faint": "#6B736E", "line": "#EFEFEC",
    "chip": "#ECEDEA", "it": "#ECEDEA", "acc": "#1F5C46", "btn": "#14231C", "btnHover": "#1F5C46",
    "draftLine": "#9DB5A8", "draftLabel": "#1F5C46", "bandBg": "#FFFFFF", "bandInk": "#14231C",
    "bandMut": "#55605A", "bandNum": "#1F5C46", "inputLine": "#D4D8D3",
}


def read_modes(src):
    """Runs the page's own Component.modes() in Node to get the demo threads."""
    m = re.search(r"class Component extends DCLogic \{.*?\n\}\n", src, re.S)
    if not m or "modes()" not in m.group(0):
        return {}
    js = ("class DCLogic { constructor(){ this.props = {}; this.state = {}; } setState(){} }\n"
          + m.group(0) + "\nprocess.stdout.write(JSON.stringify(new Component().modes()));")
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def strip_thread_loop(body):
    """Replaces the <sc-for list="{{ thread }}"> block with an empty container."""
    start = body.find('<sc-for list="{{ thread }}"')
    if start < 0:
        return body
    i, depth = start, 0
    while True:
        o = body.find("<sc-for", i + 1)
        c = body.find("</sc-for>", i + 1)
        if o != -1 and o < c:
            depth += 1
            i = o
        else:
            if depth == 0:
                end = c + len("</sc-for>")
                break
            depth -= 1
            i = c
    container = '<div id="thread" style="display: flex; flex-direction: column; gap: 4px"></div>'
    return body[:start] + container + body[end:]


def pretty(num):
    return re.sub(r"^\+1(\d{3})(\d{3})(\d{4})$", r"+1 (\1) \2-\3", num)


def fill_industry(src, ind):
    """Swaps the {{ ind.* }} placeholders in build-a-bot.dc.html for one industry's words."""
    import html
    e = html.escape
    share = ind["share"]
    vals = dict(ind)
    vals["shareThread"] = "\n".join(
        [f'<div class="it">{e(share["pitch"])}</div>',
         f'<div class="botcard"><b>{e(share["bot"])}</b><span>Built by {e(share["by"])}</span><i>Tap to make it yours</i></div>']
        + [f'<div class="me">{e(t)}</div>' for t in share["replies"]])
    vals["uses"] = "\n".join(
        f'<div class="use">\n<h3>{e(t)}</h3>\n<p class="mut">{e(d)}</p>\n<span class="ask">“{e(a)}”</span>\n</div>'
        for t, d, a in ind["uses"])
    vals["board"] = "\n".join(
        f'<div class="cbot">\n<h3>{e(t)}</h3>\n<p class="mut">{e(d)}</p>\n<a href="{{{{ smsHref }}}}">Copy this bot →</a>\n</div>'
        for t, d in ind["board"])
    vals["footer"] = "\n".join(f'<a href="{h}" style="color: var(--acc)">{e(t)}</a>' for t, h in ind["footer"])
    raw = {"shareThread", "uses", "board", "footer", "home"}
    for k, v in vals.items():
        if isinstance(v, str):
            src = src.replace("{{ ind." + k + " }}", v if k in raw else e(v, quote=False))
    return src


def convert(src, role, sms_body=None):
    helmet = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
    body = re.search(r"</helmet>(.*?)</x-dc>", src, re.S).group(1)
    title = re.search(r"<title>(.*?)</title>", src).group(1)

    body = strip_thread_loop(body)
    theme = " ".join(f"--{k}: {v};" for k, v in EVERGREEN.items())
    who = {"isa": "Your AI ISA", "tc": "Your AI TC", "bot": "Bot Builder",
           "leads": "Jen - Bayside Realty"}.get(role, "")
    sms = ""
    if role:
        sms = f"sms:{TEXT_NUMBER}?&amp;body=" + re.sub(
            r"[^A-Za-z0-9_.~-]", lambda c: "".join(f"%{b:02X}" for b in c.group(0).encode()), sms_body or SMS_BODY[role])

    body = body.replace("{{ themeVars }}", theme)
    body = body.replace("{{ name }}", SITE_NAME)
    body = body.replace("{{ initial }}", "J" if role == "leads" else SITE_NAME[:1])
    body = body.replace("{{ m.who }}", who)
    body = body.replace("{{ smsHref }}", sms)
    body = body.replace("{{ number }}", pretty(TEXT_NUMBER))
    body = body.replace("{{ numAria }}", "Copy number " + pretty(TEXT_NUMBER))
    body = body.replace(">{{ composeText }}</span>", ' data-bind="composeText"></span>')
    body = re.sub(r'onClick="\{\{\s*(\w+)\s*\}\}"', r'data-action="\1"', body)

    def sc_if(match):
        name = match.group(1)
        shown = IF_DEFAULTS.get(name, True)
        return f'<span data-if="{name}" style="display: {"contents" if shown else "none"}">'
    body = re.sub(r'<sc-if value="\{\{\s*(\w+)\s*\}\}"[^>]*>', sc_if, body)
    body = body.replace("</sc-if>", "</span>")

    body = re.sub(r'src="/_blob/[0-9a-f]+"', f'src="{TEAM_PHOTO}" loading="lazy"', body)
    for old, new in LINKS.items():
        body = body.replace(f'href="{old}', f'href="{new}')

    left = re.findall(r"\{\{[^}]*\}\}|<sc-|<dc-import|_blob|\.dc\.html", body)
    if left:
        sys.exit(f"Unconverted template parts left: {sorted(set(left))}")
    return title, helmet.strip(), body.strip()


def page(title, helmet, body, desc, path, demo, role):
    url = DOMAIN + "/" + path.replace("index.html", "")
    is404 = path == "404.html"
    data = ""
    if demo is not None:
        data = f'<script>window.DEMO_THREAD = {json.dumps(demo)};</script>\n'
    if not is404:
        data += f'<script src="/assets/site.js?v={ASSET_VERSION}" defer></script>\n'
    og = "" if is404 else f"""<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}!">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{SITE_NAME}! Hire an AI that already knows the job.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{DOMAIN}/assets/og-image.png">
"""
    robots = '<meta name="robots" content="noindex">\n' if is404 else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}{og}<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<meta name="theme-color" content="#FAF9F6">
{helmet}
{data}</head>
<body>
{body}
</body>
</html>
"""


def asset_version():
    import hashlib
    return hashlib.sha1(open(os.path.join(ROOT, "assets", "site.js"), "rb").read()).hexdigest()[:8]


ASSET_VERSION = asset_version()


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("built", rel)


def build_images():
    """Renders the og image and favicon boards to PNG, then the .ico."""
    from playwright.sync_api import sync_playwright
    from PIL import Image

    def html_for(src_name, w, h):
        src = open(os.path.join(ROOT, "src", src_name), encoding="utf-8").read()
        helmet = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
        body = re.search(r"</helmet>(.*?)</x-dc>", src, re.S).group(1)
        body = body.replace("{{ name }}", SITE_NAME)
        body = body.replace("{{ headline }}", "Hire an AI that already knows the job")
        font = ""
        local = os.environ.get("GEIST_FONT")  # optional path to Geist-Variable.ttf if Google Fonts is unreachable
        if local:
            import base64
            b64 = base64.b64encode(open(local, "rb").read()).decode()
            font = ("<style>@font-face{font-family:Geist;font-weight:100 900;"
                    f"src:url(data:font/ttf;base64,{b64}) format('truetype')}}</style>")
        return f"<!doctype html><html><head><meta charset='utf-8'>{helmet}{font}</head><body>{body}</body></html>"

    with sync_playwright() as p:
        b = p.chromium.launch()
        for src_name, out, w, h in [("og-image.dc.html", "assets/og-image.png", 1200, 630),
                                    ("favicon.dc.html", "assets/icon-512.png", 512, 512)]:
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.set_content(html_for(src_name, w, h), wait_until="networkidle")
            pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(ROOT, out), omit_background=True)
            print("built", out)
        b.close()

    icon = Image.open(os.path.join(ROOT, "assets", "icon-512.png")).convert("RGBA")
    icon.resize((192, 192), Image.LANCZOS).save(os.path.join(ROOT, "assets", "icon-192.png"))
    # Apple adds its own rounded corners, so give it a full-bleed square.
    sq = Image.new("RGBA", (512, 512), (31, 92, 70, 255))
    sq.alpha_composite(icon)
    sq.convert("RGB").resize((180, 180), Image.LANCZOS).save(os.path.join(ROOT, "assets", "apple-touch-icon.png"))
    icon.save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    print("built favicon.ico, assets/icon-192.png, assets/apple-touch-icon.png")


def main():
    for src_name, out_name, role, desc in PAGES:
        src = open(os.path.join(ROOT, "src", src_name), encoding="utf-8").read()
        title, helmet, body = convert(src, role)
        demo = read_modes(src).get(role, {}).get("thread") if role else None
        write(out_name, page(title, helmet, body, desc, out_name, demo, role))

    from industries import INDUSTRIES
    tpl = open(os.path.join(ROOT, "src", "build-a-bot.dc.html"), encoding="utf-8").read()
    bot_paths = []
    for slug, ind in INDUSTRIES.items():
        out_name = f"{slug}/build-a-bot/index.html"
        title, helmet, body = convert(fill_industry(tpl, ind), "bot", ind["smsBody"])
        write(out_name, page(title, helmet, body, ind["desc"], out_name, ind["thread"], "bot"))
        bot_paths.append(f"/{slug}/build-a-bot/")
    # The first build-a-bot link went out as /buildabot; send it to the real estate page.
    write("buildabot/index.html", '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
          '<link rel="canonical" href="https://copythatboss.com/re/build-a-bot/">'
          '<meta http-equiv="refresh" content="0; url=/re/build-a-bot/">'
          '<script>location.replace("/re/build-a-bot/" + location.search + location.hash)</script>'
          '<a href="/re/build-a-bot/">Continue</a>\n')

    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    urls = "".join(f"  <url><loc>{DOMAIN}{p}</loc></url>\n"
                   for p in ["/", "/real-estate-isa/", "/real-estate-tc/", "/re/more-leads/"] + bot_paths)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")

    if "--images" in sys.argv:
        build_images()


if __name__ == "__main__":
    main()
