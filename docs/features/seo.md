# SEO, social sharing and icons

Makes the site show up properly in search results, in link previews (iMessage,
Instagram, Facebook, X, Slack, Discord) and as a browser or home-screen icon.

## What it does

- **Search:** `<title>`, meta description, `robots` meta, canonical URL
  (`https://tandavacult.com/`), `robots.txt` (allows everything, points to the
  sitemap) and `sitemap.xml` (the home page, with the band photo and album
  cover as image entries; `/privacy` is `noindex` and left out).
- **AI search:** `llms.txt` at the root summarizes the band, the album and
  the key links in Markdown. AI crawlers aren't blocked.
- **Pages and errors:** pages are served without `.html` (`/privacy`), and
  `/privacy.html` 301s there. Unknown paths get `404.html` with a real 404
  status and a link home.
- **Server (`deploy/nginx.conf`):** `www.tandavacult.com` answers with a 301
  to the bare domain so search engines see one host; gzip for HTML, CSS, JS,
  JSON, SVG and XML; `Cache-Control: no-cache` on pages and root files, one
  day on CSS/JS and a week on images, icons and fonts (filenames aren't
  fingerprinted). Redirects are relative (`absolute_redirect off`) so they
  keep the visitor's https host.
- **Speed:** the two fonts are self-hosted latin subsets in
  `assets/fonts/` (OFL; see its README) with `font-display: swap`, and the
  first-screen ones are preloaded, so there's no request to Google. The album
  cover and band photo are served as AVIF, then WebP, then JPEG through
  `<picture>`, each at two widths, with `width`/`height` set and lazy
  loading (none are on the first screen).
- **Structured data:** a JSON-LD `WebSite`, a `MusicEvent` per show (see
  [shows.md](shows.md)) and a `MusicGroup` in `index.html` with the members,
  genre, home city, Bandcamp, Instagram and TikTok links, and the `MusicAlbum`
  *What We've Become* (out 2026-12-11 on Apple Music, with a `PreOrder` offer
  that starts at the release time; its Bandcamp page
  `/album/what-weve-become-2` is a `sameAs` link, and its tracks include
  *Featherwolf* with its Bandcamp URL). The old `/album/what-weve-become`
  listing with the wrong "May 2017" date is gone from Bandcamp (404).
- **Link previews:** Open Graph and Twitter card tags. The share image is
  `assets/og-image.jpg`, a 1200x630 crop of the band photo
  (`assets/photos/band-stone-wall.jpg`), so `summary_large_image` cards show it
  uncropped. The description mentions the December 11, 2026 release.
- **Icons:** `assets/favicon.svg` (adapts to light and dark tabs),
  `favicon.ico` (16/32/48, copied to the site root by the `Dockerfile`, since
  browsers and crawlers ask for `/favicon.ico`), `assets/apple-touch-icon.png`
  (180), and `manifest.json` with 192 and 512 PNGs. The PNG and ICO icons are
  the outlined downward triangle (the band's ▼) in off-white on the site's
  near-black (`#060608`).

## Band name

The band name is written "TANDAVA▼" everywhere a name appears: visible text,
the title, meta and Open Graph tags, JSON-LD (`name`, with `alternateName`
"Tandava" so plain-text searches still match), the manifest and alt text.
URLs, the domain and filenames keep the plain spelling.

## Updating

- After a content change, bump `<lastmod>` in `sitemap.xml`. A new indexable
  page must be added there too; `make test` fails until it is.
- `llms.txt` says the album "comes out" December 11; update it after release.
- After the release, the `PreOrder` availability in the JSON-LD and the share
  description ("out December 11, 2026") can be updated to say it's out.
- To change the share image, replace `assets/og-image.jpg` with another
  1200x630 JPEG and update `og:image:alt` / `twitter:image:alt`.

## Known limits

- `http://` to `https://` is a 307 from Coolify's shared Traefik proxy, not a
  301; changing it means editing the shared proxy, so it's left alone.
- No X/Twitter account, so there's no `twitter:site`.

## Tests

`make test` (and CI, before it deploys) serves the image and runs
`test/site.sh`: every page and root file returns 200, `/privacy.html` 301s,
unknown paths return 404 with a link home, every `href`/`src`/`srcset` and CSS
`url()` resolves, every sitemap URL resolves and every indexable page is in
the sitemap, and outbound links don't 404 (403/429 from sites that block
scripts only warn). `SKIP_OUTBOUND=1` skips the outbound part.

Earlier manual check: built the image and loaded it in Chromium at 1280px and
375px: icons, manifest, share image, `robots.txt` and `sitemap.xml` return 200
with the right content type, the JSON-LD parses, no console errors. Not
checked against live preview scrapers (Facebook Sharing Debugger, X card
validator).

## History

- Implemented 2026-12-09: share image, Open Graph and Twitter tags, the 2026
  album in the JSON-LD, the favicon set and manifest, sitemap date, and the
  "TANDAVA▼" name everywhere, the nginx config (www redirect, gzip,
  caching), sitemap images and the `WebSite` schema.
- 2026-12-09: icons redrawn with a downward triangle (Alex: no upright
  triangles).
- Implemented 2026-12-09 (marketing-site rules): `llms.txt`, the 404 page,
  extensionless URLs, self-hosted fonts, AVIF/WebP images and the
  `make test` link check. The nginx changes were tested with a local nginx
  1.24, not the Docker image (no Docker in that session); CI runs the image.
