# Analytics

Counts visits and every link click with Umami, self-hosted at
`analytics.homecloud.one`, and counts clicks on the listen buttons and social
links in Iron Young too, so they show in the band's Iron Young analytics.
Neither sets cookies, so the site needs no cookie banner.

## What it tracks

- **Page views:** every load of tandavacult.com or www.tandavacult.com.
  `data-domains` on the script tag keeps local and preview copies from counting.
- **Listen clicks:** event `listen-click` with `platform` (`bandcamp`,
  `spotify`, `apple-music`) and `location` (`hero`), sent by Umami's
  `data-umami-event` attributes on the hero buttons.
- **Press kit:** event `epk-download` (attribute on the link).
- **Booking inquiries:** event `booking-inquiry`, sent by `js/main.js` after
  the form succeeds.
- **Every other link click:** event `link-click`, sent by one delegated
  listener in `js/track.js`, so links added later are tracked without
  tagging them. Properties: `url` (destination), `label` (link text,
  aria-label or image alt), `kind` (`anchor`, `internal`, `outbound` or
  `email`) and `section` (the enclosing section's id, `nav`/`header`/`footer`,
  or `page` on the privacy and 404 pages). Links with their own
  `data-umami-event` are skipped so they aren't counted twice. Umami sends
  with fetch keepalive, so clicks that leave the page still count.

Clicks inside the Bandcamp player and the Iron Young signup iframes can't be
seen by the page (they're other sites' frames).

## Iron Young clicks

`js/track.js` also posts each click on a link inside an element with
`data-ironyoung-click` (the hero listen buttons and the footer social links)
to Iron Young's `POST https://ironyoung.com/api/v1/artist_page_clicks` with
`artist_slug=tandava` and `target=social_link`. They appear in Iron Young's
Band Manager > Analytics under clicks, as social links. Iron Young records
only the target, not which platform (its `target_id` is the id of a social
link saved on the band's Iron Young profile, and Tandava has none there), so
the per-platform split is in Umami.

- Settings are on the `js/track.js` script tag in `index.html`:
  `data-ironyoung-api`, `data-ironyoung-artist` and `data-domains` (only those
  hosts send, so local and preview copies don't count).
- It's a form-encoded `navigator.sendBeacon`: a simple cross-origin POST with
  no CORS preflight (Iron Young answers no OPTIONS request), and it survives
  the page unloading. Iron Young drops bots and signed-in Iron Young admins,
  and stores a one-way visitor hash, never the IP.
- Iron Young's API is rate limited to 60 requests a minute per IP.

## Where it lives

- `index.html`, `privacy.html`, `404.html`: the Umami `<script>` in
  `<head>` (website ID `4dd06e52-b9da-4bbc-9066-9fb3ba62e595`) and
  `js/track.js`.
- `index.html`: the `data-umami-event*` attributes on the listen buttons and
  press kit link, and `data-ironyoung-click` on the listen and social lists.

Results are in the Umami dashboard under the tandavacult.com website, with
the clicks under Events.

## Tests

No automated tests (static site). Checked in Chromium with the page served as
tandavacult.com and Umami's `/api/send` intercepted: one page view on load and
one `preorder-apple-music` event per button with the right `location`; no
console errors.

Link and Iron Young clicks (2026-12-12), in Chromium at 1280px and 375px with
Umami and Iron Young intercepted: the three listen buttons each sent one
`listen-click` and one Iron Young `social_link` beacon; the four footer social
links each sent one `link-click` and one beacon; Follow on Bandcamp sent only
a `link-click`; the pending YouTube item sent nothing. Served from another
host, nothing was sent. Production Iron Young answers a form POST from
another origin with 204 and `Access-Control-Allow-Origin: *`. A real click
reaching Iron Young's dashboard isn't verified until it's live. Not yet checked on the live site, which hadn't been deployed
since before analytics was added (the CI deploy job skips without the
`COOLIFY_API_TOKEN` secret).

## History

- Page views implemented 2026-12-07.
- Pre-order click events implemented 2026-12-09.
- 2026-12-12: pre-order event replaced by `listen-click`; `epk-download`
  and `booking-inquiry` added.
- 2026-12-12: `link-click` for every link, and Iron Young clicks for the
  listen and social links (on branch, not deployed yet).
