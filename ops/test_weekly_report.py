"""Unit tests for the weekly analytics email. Run: python3 -m unittest discover ops"""

import datetime as dt
import unittest

import weekly_report as r


def week(visitors, clicks, referrers=None, listen=None):
    return {
        "stats": {"visitors": visitors, "visits": visitors + 2, "pageviews": visitors * 3, "bounces": 1, "totaltime": 300},
        "referrers": referrers or {},
        "pages": {"/": visitors * 3},
        "events": {r.LISTEN_EVENT: clicks} if clicks else {},
        "listen": listen or {},
    }


class LastWeek(unittest.TestCase):
    def test_monday_run_covers_previous_monday_to_sunday(self):
        start, end = r.last_week(dt.date(2026, 12, 14))  # a Monday
        self.assertEqual((start.date(), end.date()), (dt.date(2026, 12, 7), dt.date(2026, 12, 13)))
        self.assertEqual((start.hour, end.hour, end.minute), (0, 23, 59))
        self.assertEqual(start.utcoffset(), dt.timedelta(hours=-8))

    def test_midweek_run_still_reports_the_last_full_week(self):
        start, _ = r.last_week(dt.date(2026, 12, 9))  # a Wednesday
        self.assertEqual(start.date(), dt.date(2026, 11, 30))

    def test_previous_is_one_week_earlier(self):
        start, end = r.last_week(dt.date(2026, 12, 14))
        p_start, p_end = r.previous(start, end)
        self.assertEqual(start - p_start, dt.timedelta(days=7))
        self.assertEqual(end - p_end, dt.timedelta(days=7))


class Change(unittest.TestCase):
    def test_cases(self):
        self.assertEqual(r.change(120, 100), "+20%")
        self.assertEqual(r.change(75, 100), "-25%")
        self.assertEqual(r.change(5, 5), "no change")
        self.assertEqual(r.change(0, 0), "no change")
        self.assertEqual(r.change(3, 0), "new")
        self.assertEqual(r.change(1001, 1000), "up")


class Summarize(unittest.TestCase):
    def setUp(self):
        self.start, self.end = r.last_week(dt.date(2026, 12, 14))

    def test_headline_numbers_and_comparison(self):
        now = week(120, 9, referrers={"instagram.com": 40}, listen={"spotify": 7, "bandcamp": 2})
        subject, text, body = r.summarize(now, week(100, 0), self.start, self.end)
        self.assertIn("120 visitors, 9 listen clicks", subject)
        self.assertIn("Dec 7 to Dec 13, 2026", subject)
        self.assertIn("Visitors: 120 (+20%, was 100)", text)
        self.assertIn("Listen clicks: 9 (new, was 0)", text)
        self.assertIn("  spotify: 7 (new)", text)
        self.assertIn("  instagram.com: 40 (new)", text)
        self.assertIn("<b>120</b>", body)

    def test_booking_inquiries_are_counted(self):
        now = week(10, 0)
        now["events"][r.BOOKING_EVENT] = 2
        _, text, _ = r.summarize(now, week(10, 0), self.start, self.end)
        self.assertIn("Booking inquiries: 2 (new, was 0)", text)

    def test_empty_week_says_none_and_does_not_divide_by_zero(self):
        empty = {"stats": {}, "referrers": {}, "pages": {}, "events": {}, "listen": {}}
        subject, text, _ = r.summarize(empty, empty, self.start, self.end)
        self.assertIn("0 visitors, 0 listen clicks", subject)
        self.assertIn("none this week", text)
        self.assertIn("Bounce rate: n/a", text)

    def test_html_escapes_referrer_names(self):
        now = week(1, 0, referrers={"<script>x": 1})
        _, _, body = r.summarize(now, week(1, 0), self.start, self.end)
        self.assertNotIn("<script>x", body)
        self.assertIn("&lt;script&gt;x", body)


class Recipients(unittest.TestCase):
    def test_one_or_several_addresses(self):
        self.assertEqual(r.recipients("a@x.com"), ["a@x.com"])
        self.assertEqual(r.recipients(" a@x.com, b@y.com ,"), ["a@x.com", "b@y.com"])


class ByKey(unittest.TestCase):
    def test_umami_rows_become_a_dict(self):
        self.assertEqual(r.by_key([{"x": "a.com", "y": 3}, {"x": None, "y": "2"}]), {"a.com": 3, "(none)": 2})
        self.assertEqual(r.by_key([{"value": "hero", "total": 4}], key="value", value="total"), {"hero": 4})
        self.assertEqual(r.by_key(None), {})


if __name__ == "__main__":
    unittest.main()
