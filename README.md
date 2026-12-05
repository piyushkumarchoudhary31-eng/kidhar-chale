# Kidhar Chale? — source backup

This branch keeps the build sources for the live site (the `gh-pages` branch holds the built website).

- `app/index.html` — the main app file. `build/build-sa.py` injects the `build/kc-*.js` and `build/kc-*.css` files plus place data (`coords.txt`, `states.js`, `sights.js`) into it.
- After building, copy `app/index.html`, `sw.js`, `manifest.json` and the files in `seo/pages` to the `gh-pages` branch. Bump the cache name in `sw.js` on every release.
- `seo/og.html` is the source of the social sharing image; `seo/shoot.py` renders it and the PNG icons.
- `seo/test.py` and `seo/perf.py` are the checks run before each release (tags, consent banner, analytics events, layout shift and speed).

Paths inside the scripts point to /home/claude/work (moved from the old scratchpad on 4 Dec 2026); change the folder at the top of each script if the workspace moves again.

## Added 28 Nov 2026 (night)
- `build/modules.txt` lists extra modules that `build-sa.py` adds before `mark();` in kc-ux: accounts (`build/acct`), tablet layout (`build/tablet`), live group trips (`build/rooms`).
- `sec/csp.py` adds the Content Security Policy to every page of the built site. Run it after copying the build into gh-pages, every time (inline script hashes change with each build).
- `backend/kidhar-chale-backend.gs` now also handles sign-in codes, encrypted sync and group trips.
- `tests/`: `gas-mock.js` runs the real backend file locally (`node tests/server.js` on port 8792); `unit.js` and `unit-rooms.js` test it directly; `e2e.py`, `e2e-rooms.py`, `full.py` (`--on` = features switched on), `xss.py`, `xss-room.py`, `offline.py` test the site in a browser. `release.sh` runs them all.

## Added 4 Dec 2026 (trust round)
- `trust/edit_pages.py` edits About, Privacy and Terms in gh-pages; `trust/make_costs_page.py` builds how-costs-work.html from the About page's head and footer; `trust/fix.js` goes to assets/fix.js; `trust/page-css-add.css` was appended to assets/page.css. Snapshots of the resulting pages are in `trust/pages/`.
- `places/make_pages.py`: BEEN list (badges), plain-word timings, report line, "updated" byline.

## Added 5 Dec 2026 (Trip Chat)
- `chat/kc-chat.js` + `chat/kc-chat.css`: Trip Chat module, listed in modules.txt (build-sa.py injects it). Understands English, Hindi script and Hinglish; drives the site's own planner (#p-go), so AI plans come through the same path when AI is on.
- Tests: chat/t_parse.py (25 sentences), t_flow.py / t_flow2.py (whole conversations), t_safety.py (injection, memory, ?ask= link, Hindi), t_shots.py (phone, laptop, dark). tests/full.py: quiz chip selector now #w-fromq.

## Added 5 Dec 2026 (premium look)
- `premium/kc-premium.css` + `premium/kc-premium.js` (last in modules.txt): softer tokens, cards, buttons, filled inputs, pill chips, frosted tab bar, sliding pill on .seg switches, smooth <details>, Ask button tucks on scroll, “Premium” mark in the hero line. `premium/page-premium.css` was appended to assets/page.css for guide pages. Tagline: “Premium trip planning · free forever”.
- Screens before/after: premium/audit.py <folder> then sheet.py <folder>.
