# Brand: logo, fonts and triangles

How TANDAVA▼ looks on every page (`index.html`, `privacy.html`, `404.html`).

## What it does

- **Logo:** `assets/logo.svg` is the "TANDAVA▼" wordmark as vector outlines
  (Libre Baskerville capitals plus a solid downward triangle exactly as tall
  as the capitals, sitting on the baseline), off-white `#f1f0ec` on a
  transparent background, so it renders the same with or without web fonts.
  It is the nav mark on every page (`alt=""`, since the link already has the
  label) and the hero `<h1>` on the home page (`alt="TANDAVA▼"`).
  `assets/logo.png` is a 2400px-wide transparent PNG of the same wordmark for
  press and anywhere an SVG won't do.
- **Band name:** always set in Baskerville. In display text (the Cinzel
  buttons on the privacy and 404 pages) it's wrapped in `<span class="band">`.
- **Triangle in text:** neither web font has ▼, so `ops/make_brand.py` builds
  two tiny fonts holding only ▼ (`assets/fonts/tandava-mark-serif.woff2` and
  `tandava-mark-display.woff2`), drawn from baseline to the cap height of
  Libre Baskerville and Cinzel. `css/style.css` puts them first in `--serif`
  and `--display` with `unicode-range: U+25BC`, so every typed "TANDAVA▼"
  has a triangle matching its letters, and nothing else changes.
- **Fonts:** Libre Baskerville (an open Baskerville) for body text, and Cinzel
  for headings, labels, buttons and the nav. Cinzel stands in
  for Trajan Pro, which is an Adobe font that can't be self-hosted; both are
  based on Roman inscriptional capitals. Both are self-hosted WOFF2 in
  `assets/fonts/` (see its README), set in `css/style.css` as `--serif` and
  `--display`.
- **Triangles:** the band's mark is the downward triangle ▼. Every triangle
  the site draws points down: the hero triangle, the scroll arrow, the
  footer mark, the section label markers (`.label::before`), the triangles in
  the starfield (`js/main.js`), the favicon, the app icons and the logo.
- **Album cover:** `assets/what-weve-become*` (JPEG, WebP, AVIF at 600 and
  1200px) is the 2026 *What We've Become* artwork (white wings on black),
  taken from Apple Music's listing. It replaced the older cover (a sky with
  an upright triangle) that belonged to the earlier release.

## Updating

- `css/style.css` and `js/main.js` are revalidated on every load
  (`Cache-Control: no-cache` in `deploy/nginx.conf`), and the pages load
  them with `?v=`. Bump that `?v=` when either changes, so browsers holding
  an older copy (once cached for a day) fetch the new one. A stale
  stylesheet on 2026-12-12 showed the new listen buttons unstyled on iPhone;
  their SVGs also carry `width`/`height` so they stay small without CSS.
- Images and icons are cached by browsers for a week and their filenames
  aren't fingerprinted, so when one is replaced, bump the `?v=` on its
  references (cover images, favicons, apple-touch icon, manifest icons) so
  visitors get the new file at once.

- To regenerate the logo and the triangle fonts, run
  `pip install fonttools brotli uharfbuzz && python3 ops/make_brand.py`,
  then render `assets/logo.png` (2400px wide, transparent) from the SVG in
  Chromium and bump the logo's `?v=`.
- To switch to real Trajan Pro: add it through Adobe Fonts or a bought web
  licence and put it in `--display` after the mark font.

## Tests

`make test` checks the logo, fonts and icons resolve. Checked by hand on
2026-12-09 in Chromium at 1440px and on an iPhone 13 viewport: no horizontal
scroll, fonts load, no console errors (other than analytics/Bandcamp, which
were blocked in that check).

## History

- Implemented 2026-12-09: SVG/PNG logo, Baskerville + Cinzel fonts (replacing
  Montserrat), all triangles pointing down; the news post no longer shows
  the cover; the old album cover replaced with the 2026 artwork.
