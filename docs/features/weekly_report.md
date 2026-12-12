# Weekly analytics email

Every Monday morning Alex gets an email summarizing the previous week of
tandavacult.com analytics from Umami (see [analytics.md](analytics.md)).

Self-hosted Umami (3.0.3 at analytics.homecloud.one) has no scheduled email
reports; Umami only offers those on Umami Cloud. So a GitHub Actions workflow
reads the Umami API and sends the email through Resend.

## What the email says

For last week (Monday 00:00 to Sunday 23:59, Pacific), each compared with the
week before:

- Visitors, visits, page views, listen clicks (`listen-click`) and booking
  inquiries (`booking-inquiry`), with the week-over-week change.
- Bounce rate and average visit length.
- Listen clicks split by platform (`bandcamp`, `spotify`, `apple-music`).
  Until 2026-12-12 this counted pre-order clicks instead.
- Top 5 referrers and top 5 pages.
- A link to the Umami dashboard.

## How it runs

- `.github/workflows/weekly-report.yml`: cron `0 16 * * 1` (16:00 UTC Monday,
  8 AM PST / 9 AM PDT) and a manual run with an optional `dry_run` that prints
  the email instead of sending it. It runs the unit tests first.
- `ops/weekly_report.py`: logs in to Umami (`/api/auth/login`), reads
  `/stats`, `/metrics` (`referrer`, `path`, `event`) and
  `/event-data/values` for both weeks, and posts to Resend's `/emails`.
  Standard library only.

## Settings

| Name | Kind | Purpose |
|---|---|---|
| `UMAMI_USERNAME`, `UMAMI_PASSWORD` | Actions secret | Umami login that can view the tandavacult.com website |
| `RESEND_API_KEY` | Actions secret | Resend key that can send from ironyoung.com |
| `REPORT_TO` | Actions variable | Recipient addresses, separated by commas |
| `REPORT_FROM` | Actions variable, optional | Sender; default `TANDAVA▼ Analytics <info@ironyoung.com>` |

Placeholders are in `ops/.env.example`. Locally, `make report` prints the
email (dry run) and `make report-test` runs the unit tests (`make test` and CI
run them too).

## Tests

`ops/test_weekly_report.py`: the week window (Pacific, DST offset), the
week-over-week wording, the email text and HTML (including escaping and an
empty week). The whole script was also run against a fake Umami API in dry
run. Not yet verified against the real Umami instance or with a real send.

## History

- Implemented 2026-12-09.
