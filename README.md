# copythatboss-site

Landing pages for https://copythatboss.com

- `/` home
- `/real-estate-isa/` AI ISA
- `/real-estate-tc/` AI TC
- `/re/more-leads/` AI ISA pitched as reviving old "not now" leads (FB ad test)
- `/<industry>/build-a-bot/` build-a-bot pages, one per industry (`/re/`, `/home-services/`). Add an industry in `industries.py`, then run `python3 build.py`. The shared layout is `src/build-a-bot.dc.html`. Old `/buildabot/` forwards to `/re/build-a-bot/`.
- `/c1/`-`/c13/`, `/post-a/`-`/post-c/` short FB tracking links that forward to the ISA page with UTM tags (edit `redirects.py`, then run `python3 redirects.py`)

Edit the design in the Claude canvas (QA feedback page), copy the `qa-*` boards into `src/`, then run `python3 build.py`.
Add `--images` to re-render the link preview image and favicons (needs Playwright; set `GEIST_FONT` to a local Geist .ttf if Google Fonts is blocked).
The texting number and PostHog key are at the top of `assets/site.js`.
