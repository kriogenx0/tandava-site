# Newsletter signup

Fans join the TANDAVA▼ mailing list from the Newsletter section of the home
page (`/#newsletter`, between About and Contact). The form is Iron Young's
signup embed for the band, so signups land in the band's subscriber list on
Iron Young (Promote > Subscribers), with Iron Young's double opt-in
confirmation email, honeypot and IP blocking.

## How it works

- `index.html`: an iframe of
  `https://ironyoung.com/embed/subscribe/tandava?theme=dark` (the code from
  the Embed button on Promote > Subscribers, with `?theme=dark` for this
  site), plus a "How we use your email" link to `/privacy#newsletter`.
- `css/style.css`: `.newsletter__frame` centers the embed, clips it to the
  form's 10px corners and replaces the embed code's inline
  style (no border, full width up to 560px). The height matches the form exactly
  (182px, 202px on phones) because the embed's page has an opaque
  background and can't resize its frame; a message that wraps to two lines
  on a phone is cut off at the bottom.
- The embed's look and wording ("Get updates from …", pink Subscribe button)
  come from Iron Young and can't be styled from this site. Its heading uses
  the band's name on Iron Young.
- The embed sets no cookies.

## Who can change it

Anyone who manages the band on Iron Young sees and exports subscribers and
emails them from there. Changing the embed's band slug means editing the
iframe `src`.

## Tests

`test/site.sh` (via `make test` and CI) checks the iframe URL resolves with
the other outbound links. Checked in Chromium at 1280px and 375px on
2026-12-09: the form fits the frame, no horizontal scroll, no console
errors from this site.

## History

- 2026-12-09: first built as a custom form posting to an njs handler that
  added addresses to a Resend segment; deployed the same day.
- 2026-12-09: replaced with the Iron Young embed at Alex's request. The njs
  handler, `/api/subscribe` and the `newsletter-signup` Umami event were
  removed. The Resend segment "TANDAVA▼ newsletter" and the Coolify
  variables `RESEND_API_KEY`/`RESEND_SEGMENT_ID` were left in place, unused.
