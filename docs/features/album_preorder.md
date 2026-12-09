# Album pre-order and release countdown

Promotes the Apple Music pre-order of *What We've Become* on the home page.

## What it does

- **Hero:** a countdown (days, hours, minutes, seconds) to the release, a label
  with the release date, and a solid "Pre-order on Apple Music" button next to
  "Listen".
- **News post:** the same pre-order button beside "Follow on Bandcamp".
- **After release:** once the release time passes, `js/main.js` hides the
  clock, changes the label to "Out now" and relabels both buttons
  "Listen on Apple Music" (same link). No deploy is needed for the switch.

## Where it lives

- `index.html`: `.countdown` with `data-release` (ISO time), and the
  `[data-preorder]` buttons.
- `js/main.js`: "Release countdown" block.
- `css/style.css`: "Release countdown" and `.post__actions`.

The release time `2026-12-11T08:00:00Z` (midnight Pacific) and the link
`https://music.apple.com/us/album/what-weve-become/6843705940` come from Apple's
iTunes lookup API for that album. Without JavaScript the label and date still
show; only the ticking clock is missing.

## Tests

No automated tests (static site; CI only smoke-tests the image). Checked in
Chromium with a mocked clock at 1280px and 375px: before release, at the
moment of release, and after; no console errors, no horizontal scroll.

## History

- Implemented 2026-12-09.
