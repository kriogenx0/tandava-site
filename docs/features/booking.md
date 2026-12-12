# Booking form and press kit

Promoters can ask to book the band from the home page, without the band's
email address ever appearing on the site.

## What it does

- **Booking form** (`#contact`, labelled Booking): name, email, date
  (optional), venue and city (optional) and "About the show". It posts JSON
  to `/api/booking` and shows the answer next to the button ("Thanks, we got
  it…" or the error, with the field marked and focused). Success also sends
  the Umami event `booking-inquiry`.
- **Email:** `deploy/booking.js` (njs inside the site's nginx) validates the
  fields and sends one plain-text email through Resend to `BOOKING_TO`, with
  the promoter's address as Reply-To, so replying answers them directly.
  The subject is "Booking inquiry: <name>, <date>".
- **Spam and abuse:** JSON-only (no cross-site form posts), hidden honeypot
  field (`website`; filled means a fake success), length limits per field,
  16 KB body cap, and a per-visitor rate limit of 10 quick tries then one a
  minute (`limit_req` in `deploy/nginx.conf`).
- **Press kit:** "download our press kit (PDF)" links to `/epk`, which
  302-redirects to the PDF in DigitalOcean Spaces:
  `https://mitera.nyc3.cdn.digitaloceanspaces.com/tandava/TANDAVA-EPK.pdf`
  (bucket `mitera`, nyc3, key `tandava/TANDAVA-EPK.pdf`, public-read, behind
  the Spaces CDN, cached for an hour). To update it, upload a new PDF to the
  same key; `/epk` never changes. Clicks are the Umami event `epk-download`.

## Settings

Runtime variables on the Coolify app (see `deploy/.env.example`), never in
the repo, since the repo is public:

| Variable | Purpose |
|---|---|
| `RESEND_API_KEY` | Resend key that can send from the sender's domain |
| `BOOKING_TO` | Where inquiries go (the band's booking inbox) |
| `BOOKING_FROM` | Optional sender, default `TANDAVA▼ Booking <info@ironyoung.com>` |

Without `RESEND_API_KEY` or `BOOKING_TO` the endpoint answers 503, so local
and CI runs never send email.

## Tests

`make test` (test/site.sh) checks `/api/booking` answers 403 to GET, 415 to
form posts, 400 for bad JSON, a missing name or bad email (with a JSON
`field`), 200 for a filled honeypot, 503 without settings, 413 for an
oversized body, that the address isn't in the page, and that `/epk`
redirects. On 2026-12-12 a container with a real Resend key sent a test
inquiry to Resend's test inbox (delivered, Reply-To set). The form's
validation and success message were checked in Chromium.

## History

- Implemented 2026-12-12. Replaced "Message us on Bandcamp" as the booking
  contact (Bandcamp stays the contact for everything else).
