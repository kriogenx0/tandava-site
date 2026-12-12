# Analytics

Counts visits and button clicks with Umami, self-hosted at
`analytics.homecloud.one`. Umami is cookieless and stores no IP addresses, so
the site needs no cookie banner.

## What it tracks

- **Page views:** every load of tandavacult.com or www.tandavacult.com.
  `data-domains` on the script tag keeps local and preview copies from counting.
- **Listen clicks:** event `listen-click` with `platform` (`bandcamp`,
  `spotify`, `apple-music`) and `location` (`hero`), sent by Umami's
  `data-umami-event` attributes on the hero buttons.
- **Press kit:** event `epk-download` (attribute on the link).
- **Booking inquiries:** event `booking-inquiry`, sent by `js/main.js` after
  the form succeeds.

## Where it lives

- `index.html`: the Umami `<script>` in `<head>` (website ID
  `4dd06e52-b9da-4bbc-9066-9fb3ba62e595`) and the `data-umami-event*`
  attributes on the listen buttons and press kit link.

Results are in the Umami dashboard under the tandavacult.com website, with
the clicks under Events.

## Tests

No automated tests (static site). Checked in Chromium with the page served as
tandavacult.com and Umami's `/api/send` intercepted: one page view on load and
one `preorder-apple-music` event per button with the right `location`; no
console errors. Not yet checked on the live site, which hadn't been deployed
since before analytics was added (the CI deploy job skips without the
`COOLIFY_API_TOKEN` secret).

## History

- Page views implemented 2026-12-07.
- Pre-order click events implemented 2026-12-09.
- 2026-12-12: pre-order event replaced by `listen-click`; `epk-download`
  and `booking-inquiry` added.
