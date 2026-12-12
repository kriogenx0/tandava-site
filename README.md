# Tandava Cult

Static band website served by nginx in Docker. The nginx site config is
`deploy/nginx.conf` (www-to-bare redirect, gzip, cache headers, the booking
endpoint and the `/epk` redirect); `deploy/nginx-main.conf` loads njs.

## Local development

Run `make run` to build and serve the site at http://localhost:8080, or `make dev`
to serve local files with changes visible on refresh. Stop it with `make stop`.
`make test` builds and serves the image and checks pages, redirects, the 404
page, the sitemap and every link (`test/site.sh`; CI runs it before deploying).

## Newsletter signup

The home page's signup form is Iron Young's embed for the band
(`ironyoung.com/embed/subscribe/tandava`); subscribers are managed on Iron
Young. See `docs/features/newsletter.md`.

## Booking form and press kit

The Booking form posts to `/api/booking`, an njs handler in the site's nginx
(`deploy/booking.js`) that emails the inquiry through Resend. It needs the
Coolify runtime variables `RESEND_API_KEY` and `BOOKING_TO` (optional
`BOOKING_FROM`; see `deploy/.env.example`); without them it answers 503.
`/epk` redirects to the press kit PDF in DigitalOcean Spaces. See
`docs/features/booking.md`.

## Weekly analytics email

`.github/workflows/weekly-report.yml` emails last week's Umami numbers every
Monday through Resend (`ops/weekly_report.py`). It needs the repo secrets
`UMAMI_USERNAME`, `UMAMI_PASSWORD` and `RESEND_API_KEY` and the variable
`REPORT_TO`; see `docs/features/weekly_report.md`.

## Production

Coolify deploys `kriogenx0/tandava-site`, branch `main`, using
`/deploy/Dockerfile.coolify` (build-time variable `IMAGE_TAG`). Set Ports Exposes to `80` and leave Ports Mappings empty.
The image includes an HTTP health check.

Configure these application domains:

- https://tandavacult.com
- https://www.tandavacult.com

Coolify's shared Traefik proxy owns public HTTP/HTTPS and issues and renews the
Let's Encrypt certificates. The shared proxy configuration redirects `www` to
the canonical bare domain and sends this application's ACME requests to
Traefik's internal handler. There is no host nginx vhost for Tandava Cult.

Other sites on the server still use nginx through separate fallback routes.
The shared proxy's Docker-provider constraint includes Tandava's application UUID
`xo21thln4klu8n0zrnpctf5e`; its HTTP, ACME, and TLS fallback rules exclude both
Tandava hostnames. Preserve these rules when editing the shared proxy.

Nothing is built on the VPS. On `main`, CI (`.github/workflows/ci.yml`) builds
`/Dockerfile`, checks the home page answers, runs `test/site.sh`, pushes the image to
`ghcr.io/kriogenx0/tandava-site/prod:sha-<commit>` (and `latest`), then its deploy job
sets Coolify's build-time `IMAGE_TAG` to that tag and deploys. Coolify builds
`deploy/Dockerfile.coolify`, which only pulls the image, and Auto Deploy is off.
The deploy job needs the `COOLIFY_API_TOKEN` repo secret; without it the image
is pushed and the deploy is skipped with a warning. A failed deploy leaves the
running container in place.

The former SSH/rsync/host Certbot deployment scripts are removed. The old host configuration is backed up at
`/root/tandavacult-coolify-20261014/` for rollback.
