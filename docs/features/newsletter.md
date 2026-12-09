# Newsletter signup

Fans join the TANDAVA▼ mailing list from the Newsletter section of the home
page (`/#newsletter`, between About and Contact). Addresses go into the
**TANDAVA▼ newsletter** segment in Resend, the same Resend account that sends
the weekly analytics email.

## How it works

- `index.html`: the form (email field, a hidden honeypot field `website`,
  "Join the list" button, a live status line and a link to `/privacy#newsletter`).
- `js/main.js`: posts `{"email", "website"}` as JSON to `/api/subscribe`,
  disables the button and shows "Joining…" while it waits, then shows the
  answer (success, invalid address, rate limit, network error). A success sends
  the Umami event `newsletter-signup` (no address is sent to Umami).
- `deploy/subscribe.js`: an njs handler that runs inside nginx, so the site is
  still one nginx container and the Resend key never reaches the browser. It
  requires a JSON content type (so other sites can't post without a CORS
  preflight, which is never allowed), validates and lowercases the address,
  silently accepts honeypot hits, and calls Resend `POST /contacts` with the
  segment. A repeat signup is harmless: Resend accepts it and keeps one
  contact.
- `deploy/nginx.conf`: `location = /api/subscribe` allows only POST, caps the
  body at 2 KB and rate-limits each visitor (by Traefik's `X-Real-Ip`) to 12
  quick tries, then one every 6 seconds.
- `deploy/nginx-main.conf` loads the njs module and passes the env vars through;
  `deploy/resolver.conf.template` gives nginx the container's DNS servers.

## Responses

| Status | When |
|---|---|
| 200 | Added (or honeypot filled) |
| 400 | Bad JSON or not an email address |
| 403 | Not a POST |
| 413 | Body over 2 KB |
| 415 | Not `Content-Type: application/json` |
| 429 | Rate limit |
| 502 | Resend failed or couldn't be reached (logged to nginx's error log) |
| 503 | `RESEND_API_KEY` or `RESEND_SEGMENT_ID` not set |

All bodies are `{"message": "..."}`.

## Configuration

Runtime variables on the Coolify application (see `deploy/.env.example`):

- `RESEND_API_KEY`: a full-access Resend key (contacts need it).
- `RESEND_SEGMENT_ID`: `cf8e96de-bc1c-4a96-aef8-4d6e20db442f`.

Local runs and CI leave them unset, so they never touch Resend.

## Sending

The site only collects addresses. Send newsletters as Resend Broadcasts to the
segment; Broadcasts add an unsubscribe link, which the privacy page promises.
Resend's unsubscribe flag is account-wide, so the handler never changes it.
Sending from a tandavacult.com address needs that domain verified in Resend
(today only kriogenx.com, homecloud.one and perfectink.org are). There is no
confirmation (double opt-in) email.

## Privacy

`/privacy` has a Newsletter section: what's kept, that Resend stores it, that
every email can unsubscribe, and that people can ask for deletion.

## Tests

`test/site.sh` (via `make test` and CI) checks the endpoint's 403, 415, 400,
413, honeypot 200 and no-key 503 answers and that errors are JSON. Checked by
hand on 2026-12-09 in the Docker image with a real key: a signup landed in the
segment (test contact deleted afterwards), a repeat signup returned 200, and
the 13th quick request got 429. Checked in Chromium at 1280px and 375px:
empty, invalid and successful submits show the right message, no horizontal
scroll, 44px-tall controls, no console errors.

## History

- Implemented and deployed 2026-12-09 (main 81d9645). Coolify variables set
  the same day; a live signup on tandavacult.com reached the segment (test
  contact deleted).
