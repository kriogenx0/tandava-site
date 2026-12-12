# Fonts

Self-hosted copies of two Google Fonts (Libre Baskerville for text, Cinzel for
display), latin subset only (the site is in English), in WOFF2. Both are under the SIL Open Font License 1.1, which allows
self-hosting: https://openfontlicense.org

| File | Font | Source |
|---|---|---|
| `cinzel-latin.woff2` | Cinzel, variable weight (400 to 700) | https://fonts.google.com/specimen/Cinzel |
| `libre-baskerville-latin.woff2` | Libre Baskerville Regular | https://fonts.google.com/specimen/Libre+Baskerville |
| `libre-baskerville-italic-latin.woff2` | Libre Baskerville Italic | https://fonts.google.com/specimen/Libre+Baskerville |

`tandava-mark-serif.woff2` and `tandava-mark-display.woff2` hold only the
band's ▼, sized to each font's capitals; `ops/make_brand.py` builds them (see
docs/features/brand.md).

The @font-face rules are at the top of `css/style.css`; the two used on the
first screen are preloaded in `index.html`.

Cinzel stands in for Trajan Pro, the band's display face. Trajan Pro is an
Adobe font whose licence doesn't allow self-hosting it. To use the real one,
either serve it through Adobe Fonts (a Creative Cloud web project) or buy a
web licence and replace `cinzel-latin.woff2`. The `assets/logo.svg` wordmark
is Libre Baskerville outlines, so it needs no font to render.
