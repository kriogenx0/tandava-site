# SEO, social sharing and icons

Makes the site show up properly in search results, in link previews (iMessage,
Instagram, Facebook, X, Slack, Discord) and as a browser or home-screen icon.

## What it does

- **Search:** `<title>`, meta description, `robots` meta, canonical URL
  (`https://tandavacult.com/`), `robots.txt` (allows everything, points to the
  sitemap) and `sitemap.xml` (the one page, with the band photo and album
  cover as image entries).
- **Server (`deploy/nginx.conf`):** `www.tandavacult.com` answers with a 301
  to the bare domain so search engines see one host; gzip for HTML, CSS, JS,
  JSON, SVG and XML; `Cache-Control: no-cache` on the page, one day on CSS/JS
  and a week on images and icons (filenames aren't fingerprinted).
- **Structured data:** a JSON-LD `WebSite` and a `MusicGroup` in `index.html` with the members,
  genre, home city, Bandcamp and Instagram links, and the `MusicAlbum`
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
  the outlined triangle in off-white on the site's near-black (`#060608`).

## Band name

The band name is written "TANDAVA▼" everywhere a name appears: visible text,
the title, meta and Open Graph tags, JSON-LD (`name`, with `alternateName`
"Tandava" so plain-text searches still match), the manifest and alt text.
URLs, the domain and filenames keep the plain spelling.

## Updating

- After a content change, bump `<lastmod>` in `sitemap.xml`.
- After the release, the `PreOrder` availability in the JSON-LD and the share
  description ("out December 11, 2026") can be updated to say it's out.
- To change the share image, replace `assets/og-image.jpg` with another
  1200x630 JPEG and update `og:image:alt` / `twitter:image:alt`.

## Known limits

- `http://` to `https://` is a 307 from Coolify's shared Traefik proxy, not a
  301; changing it means editing the shared proxy, so it's left alone.
- No X/Twitter account, so there's no `twitter:site`.

## Tests

No automated tests (static site; CI smoke-tests the image). Checked by building
the Docker image and loading it in Chromium at 1280px and 375px: every icon,
the manifest, the share image, `robots.txt` and `sitemap.xml` return 200 with
the right content type, the JSON-LD parses, no console errors or failed
requests, no horizontal scroll. Not checked against live preview scrapers
(Facebook Sharing Debugger, X card validator) since it isn't deployed yet.

## History

- Implemented 2026-12-09: share image, Open Graph and Twitter tags, the 2026
  album in the JSON-LD, the favicon set and manifest, sitemap date, and the
  "TANDAVA▼" name everywhere, the nginx config (www redirect, gzip,
  caching), sitemap images and the `WebSite` schema.
