#!/usr/bin/env python3
"""Writes short tracking links, e.g. copythatboss.com/c5, for FB posts and comments.

Each short path is a tiny page that forwards to a landing page with UTM tags,
so PostHog sees which post or comment a visit came from while the link we
paste on Facebook stays clean. Any extra query string (like Facebook's fbclid)
is passed along.

Add or change a row in LINKS, then run:  python3 redirects.py
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://copythatboss.com"
ISA = "/real-estate-isa/"

# short path -> (landing page, utm_medium, utm_campaign)
LINKS = {f"c{n}": (ISA, "comment", "mastermind") for n in range(1, 11)}
LINKS.update({f"c{n}": (ISA, "comment", "leaders") for n in range(11, 14)})
LINKS.update({
    "post-a": (ISA, "post", "mastermind"),
    "post-b": (ISA, "dm", "group"),
    "post-c": (ISA, "post", "leaders"),
})

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>AI ISA for real estate agents | Copy that, Boss!</title>
<meta name="description" content="An AI ISA for real estate agents. Every new lead texted, qualified and booked for a tour.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Copy that, Boss!">
<meta property="og:title" content="AI ISA for real estate agents | Copy that, Boss!">
<meta property="og:description" content="An AI ISA for real estate agents. Every new lead texted, qualified and booked for a tour.">
<meta property="og:image" content="{domain}/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<meta http-equiv="refresh" content="0; url={target}">
<script>
  (function () {{
    var t = "{target}";
    var q = location.search.slice(1);
    location.replace(t + (q ? "&" + q : "") + location.hash);
  }})();
</script>
</head>
<body>
<a href="{target}">Continue to Copy that, Boss!</a>
</body>
</html>
"""


def main():
    for path, (page, medium, campaign) in LINKS.items():
        target = (f"{page}?utm_source=fb&utm_medium={medium}"
                  f"&utm_campaign={campaign}&utm_content={path}")
        out = os.path.join(ROOT, path, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(PAGE.format(domain=DOMAIN, target=target))
        print(f"/{path} -> {target}")


if __name__ == "__main__":
    main()
