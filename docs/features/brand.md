# Brand: logo, fonts and triangles

How TANDAVA▼ looks on every page (`index.html`, `privacy.html`, `404.html`).

## What it does

- **Logo:** `assets/logo.svg` is the "TANDAVA▼" wordmark as vector outlines
  (Cinzel letters plus a solid downward triangle), off-white `#f1f0ec` on a
  transparent background, so it renders the same with or without web fonts.
  It is the nav mark on every page (`alt=""`, since the link already has the
  label) and the hero `<h1>` on the home page (`alt="TANDAVA▼"`).
  `assets/logo.png` is a 2400px-wide transparent PNG of the same wordmark for
  press and anywhere an SVG won't do.
- **Fonts:** Libre Baskerville (an open Baskerville) for body text, and Cinzel
  for headings, labels, buttons, the nav and the countdown. Cinzel stands in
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

- Images and icons are cached by browsers for a week and their filenames
  aren't fingerprinted, so when one is replaced, bump the `?v=` on its
  references (cover images, favicons, apple-touch icon, manifest icons) so
  visitors get the new file at once.

- To regenerate the logo (for example in another weight), draw the Cinzel
  glyph outlines for "TANDAVA" with fontTools and append the triangle path;
  render the PNG from the SVG in Chromium.
- To switch to real Trajan Pro: add it through Adobe Fonts or a bought web
  licence and put it first in `--display` (and redraw the logo with it).

## Tests

`make test` checks the logo, fonts and icons resolve. Checked by hand on
2026-12-09 in Chromium at 1440px and on an iPhone 13 viewport: no horizontal
scroll, fonts load, no console errors (other than analytics/Bandcamp, which
were blocked in that check).

## History

- Implemented 2026-12-09: SVG/PNG logo, Baskerville + Cinzel fonts (replacing
  Montserrat), all triangles pointing down; the news post no longer shows
  the cover; the old album cover replaced with the 2026 artwork.
