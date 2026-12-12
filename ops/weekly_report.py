#!/usr/bin/env python3
"""Weekly analytics email for tandavacult.com.

Self-hosted Umami has no scheduled email reports (that is an Umami Cloud
feature), so the Weekly report workflow runs this every Monday. It reads last
week's numbers (Monday to Sunday, Pacific time) from the Umami API, compares
them with the week before, and emails a short summary through Resend.

Standard library only, so the workflow needs no install step.

Environment:
  UMAMI_USERNAME, UMAMI_PASSWORD  Umami login with view access to the site
  RESEND_API_KEY                  Resend key allowed to send from REPORT_FROM's domain
  REPORT_TO                       recipient address, or several separated by commas
  REPORT_FROM                     optional sender (default below)
  DRY_RUN=1                       print the email instead of sending it
"""

import datetime as dt
import html
import json
import os
import sys
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

UMAMI_URL = "https://analytics.homecloud.one"
WEBSITE_ID = "4dd06e52-b9da-4bbc-9066-9fb3ba62e595"
LISTEN_EVENT = "listen-click"  # the hero's Bandcamp / Spotify / Apple Music buttons
BOOKING_EVENT = "booking-inquiry"
TIMEZONE = ZoneInfo("America/Los_Angeles")
DEFAULT_FROM = "TANDAVA▼ Analytics <info@ironyoung.com>"
TOP_N = 5


# ---- dates and numbers (pure, unit tested) ----

def last_week(today):
    """(start, end) datetimes of the last full Monday-to-Sunday week before `today`."""
    monday = today - dt.timedelta(days=today.weekday() + 7)
    start = dt.datetime.combine(monday, dt.time.min, TIMEZONE)
    end = dt.datetime.combine(monday + dt.timedelta(days=6), dt.time.max, TIMEZONE)
    return start, end


def previous(start, end):
    """The same window one week earlier."""
    week = dt.timedelta(days=7)
    return start - week, end - week


def ms(when):
    return int(when.timestamp() * 1000)


def change(now, before):
    """Week-over-week change as text, such as "+12%", "-3%", "no change" or "new"."""
    if now == before:
        return "no change"
    if not before:
        return "new"
    pct = round((now - before) * 100 / before)
    return f"{pct:+d}%" if pct else ("up" if now > before else "down")


def by_key(rows, key="x", value="y"):
    return {str(r.get(key) or "(none)"): int(r.get(value) or 0) for r in rows or []}


def duration(seconds):
    seconds = int(seconds)
    return f"{seconds // 60}m {seconds % 60:02d}s"


# ---- Umami API ----

def request(url, data=None, headers=None):
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers={"Accept": "application/json", **(headers or {})})
    if body:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


class Umami:
    def __init__(self, base, username, password):
        self.base = base.rstrip("/")
        token = request(f"{self.base}/api/auth/login", {"username": username, "password": password})["token"]
        self.headers = {"Authorization": f"Bearer {token}"}

    def get(self, path, **params):
        query = urllib.parse.urlencode(params)
        return request(f"{self.base}/api/websites/{WEBSITE_ID}/{path}?{query}", headers=self.headers)

    def week(self, start, end):
        span = {"startAt": ms(start), "endAt": ms(end)}
        return {
            "stats": self.get("stats", **span),
            "referrers": by_key(self.get("metrics", type="referrer", limit=TOP_N, **span)),
            "pages": by_key(self.get("metrics", type="path", limit=TOP_N, **span)),
            "events": by_key(self.get("metrics", type="event", **span)),
            "listen": by_key(
                self.get("event-data/values", event=LISTEN_EVENT, propertyName="platform", **span),
                key="value", value="total",
            ),
        }


# ---- the email (pure, unit tested) ----

def summarize(now, before, start, end):
    """Builds (subject, text, html) from two weeks of Umami data."""
    s, p = now["stats"], before["stats"]
    clicks, clicks_before = now["events"].get(LISTEN_EVENT, 0), before["events"].get(LISTEN_EVENT, 0)
    visits = int(s.get("visits") or 0)
    time_per_visit = duration(int(s.get("totaltime") or 0) / visits) if visits else "0m 00s"
    bounce = f"{round(int(s.get('bounces') or 0) * 100 / visits)}%" if visits else "n/a"

    headline = [
        ("Visitors", int(s.get("visitors") or 0), int(p.get("visitors") or 0)),
        ("Visits", visits, int(p.get("visits") or 0)),
        ("Page views", int(s.get("pageviews") or 0), int(p.get("pageviews") or 0)),
        ("Listen clicks", clicks, clicks_before),
        ("Booking inquiries", now["events"].get(BOOKING_EVENT, 0), before["events"].get(BOOKING_EVENT, 0)),
    ]
    lists = [
        ("Listen clicks by platform", now["listen"], before["listen"]),
        ("Top referrers", now["referrers"], before["referrers"]),
        ("Top pages", now["pages"], before["pages"]),
    ]
    week = f"{start:%b %-d} to {end:%b %-d, %Y}"
    subject = f"TANDAVA▼ weekly analytics: {headline[0][1]} visitors, {clicks} listen clicks ({week})"
    dashboard = f"{UMAMI_URL}/websites/{WEBSITE_ID}"

    text = [f"tandavacult.com, {week} (Pacific), compared with the week before", ""]
    for label, a, b in headline:
        text.append(f"{label}: {a} ({change(a, b)}, was {b})")
    text.append(f"Bounce rate: {bounce}. Average visit: {time_per_visit}.")
    for title, rows, prev_rows in lists:
        text += ["", f"{title}:"]
        text += [f"  {k}: {v} ({change(v, prev_rows.get(k, 0))})" for k, v in rows.items()] or ["  none this week"]
    text += ["", f"Full dashboard: {dashboard}"]

    e = html.escape
    cell = 'style="padding:4px 12px 4px 0"'
    rows_html = "".join(
        f"<tr><td {cell}>{e(label)}</td><td {cell}><b>{a}</b></td><td {cell}>{e(change(a, b))} (was {b})</td></tr>"
        for label, a, b in headline
    )
    parts = [
        f"<p>tandavacult.com, {e(week)} (Pacific), compared with the week before.</p>",
        f"<table>{rows_html}</table>",
        f"<p>Bounce rate: {bounce}. Average visit: {time_per_visit}.</p>",
    ]
    for title, rows, prev_rows in lists:
        items = "".join(f"<li>{e(k)}: {v} ({e(change(v, prev_rows.get(k, 0)))})</li>" for k, v in rows.items())
        parts.append(f"<h3>{e(title)}</h3><ul>{items or '<li>none this week</li>'}</ul>")
    parts.append(f'<p><a href="{e(dashboard)}">Open the Umami dashboard</a></p>')
    body = f'<div style="font-family:-apple-system,Helvetica,Arial,sans-serif;font-size:15px">{"".join(parts)}</div>'
    return subject, "\n".join(text), body


# ---- sending ----

def recipients(value):
    """REPORT_TO as a list: "a@x.com, b@y.com" -> ["a@x.com", "b@y.com"]."""
    return [address.strip() for address in value.split(",") if address.strip()]


def send(api_key, sender, to, subject, text, body):
    return request(
        "https://api.resend.com/emails",
        {"from": sender, "to": recipients(to), "subject": subject, "text": text, "html": body},
        {"Authorization": f"Bearer {api_key}", "User-Agent": "tandava-weekly-report"},
    )


def main():
    env = os.environ
    dry_run = env.get("DRY_RUN") == "1"
    needed = ["UMAMI_USERNAME", "UMAMI_PASSWORD"] + ([] if dry_run else ["RESEND_API_KEY", "REPORT_TO"])
    missing = [name for name in needed if not env.get(name)]
    if missing:
        sys.exit(f"Missing settings: {', '.join(missing)}")

    start, end = last_week(dt.datetime.now(TIMEZONE).date())
    umami = Umami(env.get("UMAMI_URL", UMAMI_URL), env["UMAMI_USERNAME"], env["UMAMI_PASSWORD"])
    subject, text, body = summarize(umami.week(start, end), umami.week(*previous(start, end)), start, end)

    if dry_run:
        print(f"Subject: {subject}\n\n{text}")
        return
    result = send(env["RESEND_API_KEY"], env.get("REPORT_FROM") or DEFAULT_FROM, env["REPORT_TO"], subject, text, body)
    print(f"Sent weekly report for {start:%Y-%m-%d} to {end:%Y-%m-%d} (Resend id {result.get('id')})")


if __name__ == "__main__":
    main()
