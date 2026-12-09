#!/usr/bin/env python3
"""Builds the static site from the design sources in src/.

src/*.dc.html are exported from the Claude design canvas. This script turns
them into plain HTML pages that GitHub Pages can serve:

  src/home.dc.html            -> index.html
  src/real-estate-isa.dc.html -> real-estate-isa/index.html
  src/real-estate-tc.dc.html  -> real-estate-tc/index.html

Run:  python3 build.py
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_NAME = "Copy that, Boss"
DOMAIN = "https://copythatboss.com"

PAGES = [
    # (source, output, demo mode or None, meta description)
    ("home.dc.html", "index.html", None,
     "AI hires for real estate agents that already know the job. Text them like a new hire."),
    ("real-estate-isa.dc.html", "real-estate-isa/index.html", "isa",
     "An AI ISA for real estate agents. Every new lead texted back fast, qualified and booked for a tour."),
    ("real-estate-tc.dc.html", "real-estate-tc/index.html", "tc",
     "An AI TC for real estate agents. Every deal chased from contract to close."),
]

LINKS = {
    "Main.dc.html": "/",
    "real-estate-isa.dc.html": "/real-estate-isa/",
    "real-estate-tc.dc.html": "/real-estate-tc/",
}

# Starting visibility for each branch; site.js takes over once loaded.
IF_DEFAULTS = {
    "notTried": True, "tried": False,
    "notJoined": True, "joined": False,
    "composeIdle": True, "composing": False,
}

# Team headshots, served from Redcar's own site (redcar.ai/company).
CDN = "https://cdn.prod.website-files.com/66a69cba1dec5717a0b52596/"
TEAM_PHOTOS = {
    "Jeff Chen": CDN + "6aa95e3184a0187c794011a3_jeff%20chen.png",
    "CJ": CDN + "6aa95e318792471507298cd0_cj.png",
    "Ben Wu": CDN + "6aa95e310abced987601d54f_benwu.png",
}

EVERGREEN = {
    "bg": "#FAF9F6", "ink": "#14231C", "mut": "#55605A", "line": "#EFEFEC", "chip": "#ECEDEA",
    "it": "#ECEDEA", "acc": "#1F5C46", "btn": "#14231C", "btnHover": "#1F5C46",
    "draftLine": "#9DB5A8", "draftLabel": "#1F5C46", "bandBg": "#FFFFFF", "bandInk": "#14231C",
    "bandMut": "#55605A", "bandNum": "#1F5C46", "inputLine": "#D4D8D3",
}


def read_modes(src):
    """Runs the page's own Component.modes() in Node to get the demo threads."""
    m = re.search(r"class Component extends DCLogic \{.*?\n\}\n", src, re.S)
    if not m:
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


def convert(src, mode):
    helmet = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
    body = re.search(r"</helmet>(.*?)</x-dc>", src, re.S).group(1)
    title = re.search(r"<title>(.*?)</title>", src).group(1)

    body = strip_thread_loop(body)
    theme = " ".join(f"--{k}: {v};" for k, v in EVERGREEN.items())
    initial = re.sub(r"[^A-Za-z]", "", SITE_NAME)[:1] or "A"
    who = {"isa": "Your AI ISA", "tc": "Your AI TC"}.get(mode, "")

    body = body.replace("{{ themeVars }}", theme)
    body = body.replace("{{ name }}", SITE_NAME)
    body = body.replace("{{ initial }}", initial)
    body = body.replace("{{ m.who }}", who)
    body = body.replace(">{{ composeText }}</span>", ' data-bind="composeText"></span>')

    def sc_if(match):
        name = match.group(1)
        shown = IF_DEFAULTS.get(name, True)
        return f'<div data-if="{name}" style="display: {"contents" if shown else "none"}">'
    body = re.sub(r'<sc-if value="\{\{\s*(\w+)\s*\}\}"[^>]*>', sc_if, body)
    body = body.replace("</sc-if>", "</div>")
    body = re.sub(r'\s(?:value|onChange)="\{\{[^}]*\}\}"', "", body)
    body = re.sub(r'onSubmit="\{\{\s*(\w+)\s*\}\}"', r'data-submit="\1"', body)

    def photo(match):
        who = match.group(1)
        src = TEAM_PHOTOS.get(who)
        if not src:
            return match.group(0)
        return (f'<img src="{src}" alt="{who}" width="112" height="112" loading="lazy" '
                f'style="display: block; width: 112px; height: 112px; margin: 0 auto 12px; border-radius: 999px; object-fit: cover; background: var(--chip)">')
    body = re.sub(r'<div role="img" aria-label="Photo of ([^"]+)"[^>]*>Photo</div>', photo, body)

    for old, new in LINKS.items():
        body = body.replace(f'href="{old}', f'href="{new}')

    left = re.findall(r"\{\{[^}]*\}\}|<sc-|<dc-import", body)
    if left:
        sys.exit(f"Unconverted template parts left: {sorted(set(left))}")
    return title, helmet.strip(), body.strip()


def page(title, helmet, body, desc, path, demo):
    url = DOMAIN + "/" + path.replace("index.html", "")
    data = ""
    if demo is not None:
        data = f'<script>window.DEMO_THREAD = {json.dumps(demo)};</script>\n'
    data += f'<script src="/assets/site.js?v={ASSET_VERSION}" defer></script>\n'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} - Copy that, Boss!</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Ccircle cx='8' cy='8' r='7' fill='%23F60404'/%3E%3C/svg%3E">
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


def main():
    for src_name, out_name, mode, desc in PAGES:
        src = open(os.path.join(ROOT, "src", src_name), encoding="utf-8").read()
        title, helmet, body = convert(src, mode)
        demo = read_modes(src).get(mode, {}).get("thread") if mode else None
        out_path = os.path.join(ROOT, out_name)
        os.makedirs(os.path.dirname(out_path) or ROOT, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(page(title, helmet, body, desc, out_name, demo))
        print("built", out_name)


if __name__ == "__main__":
    main()
