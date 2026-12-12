# Privacy page

`/privacy` (`privacy.html`) tells visitors what the site collects. The home
page footer links to it, and so do the privacy and 404 pages.

## What it says

- The site sets no cookies, shows no ads and doesn't track across sites. It
  only asks for personal details for the newsletter or a booking inquiry.
- The newsletter form is Iron Young's embed: Iron Young keeps the address
  and signup IP and sends a confirmation email; addresses are used only for
  band news, never sold; every email can unsubscribe and people can ask for
  deletion; Iron Young's privacy policy also applies (see
  [newsletter.md](newsletter.md)). `/privacy#newsletter` is linked under the
  form.
- Visits are counted with the self-hosted, cookie-free Umami (see
  [analytics.md](analytics.md)), including which links are clicked.
- Clicks on the listen buttons and social links are also counted by Iron
  Young: a click, the browser type and a one-way visitor hash, no IP.
- Booking inquiries (`/privacy#booking`) are emailed to the band through
  Resend and not stored by the site (see [booking.md](booking.md)).
- The server keeps short-lived request logs, including IP addresses.
- The Bandcamp player and the Bandcamp, Spotify, Apple Music and Instagram
  links fall under those services' own policies; the press kit is served
  from DigitalOcean Spaces.
- Questions go to the band's Bandcamp inbox.

## Details

- It's `noindex, follow`, so it isn't in `sitemap.xml`, but it has a
  canonical URL and its own Open Graph tags. It loads Umami but not
  `js/main.js` (no stars or booking form).
- It shares the site's stylesheet (`.page` styles in `css/style.css`) and a
  simple header with the TANDAVA▼ mark linking home.
- Keep it true: if analytics, embeds or hosting change, update this page.

## Tests

`test/site.sh` (via `make test` and CI) checks `/privacy` returns 200, that
`/privacy.html` 301s to it, and that its links and assets resolve. Checked in
Chromium at 1280px and 375px: no horizontal scroll, no console errors.

## History

- Implemented 2026-12-09, for the marketing-site rule that the footer links to
  a privacy policy. Not deployed until main is pushed. The wording is a
  plain summary, not reviewed by a lawyer.
