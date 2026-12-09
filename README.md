# copythatboss-site

Landing pages for https://copythatboss.com

- `/` home
- `/real-estate-isa/` AI ISA
- `/real-estate-tc/` AI TC

Edit the design in the Claude canvas (QA feedback page), copy the `qa-*` boards into `src/`, then run `python3 build.py`.
Add `--images` to re-render the link preview image and favicons (needs Playwright; set `GEIST_FONT` to a local Geist .ttf if Google Fonts is blocked).
The texting number and PostHog key are at the top of `assets/site.js`.
