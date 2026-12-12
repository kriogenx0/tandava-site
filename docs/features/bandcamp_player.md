# Bandcamp player

Lets visitors hear all of *What We've Become* on the home page.

## What it does

- **Music section:** Bandcamp's embedded album player (all 11 tracks
  playable, with next/previous) above the album's tracklist. "Open on
  Bandcamp" and the cover link to the album.
- **News post:** a "Listen to the album" button that jumps to `#music`.

## Where it lives

- `index.html`: `.release` in `#music` (the `iframe.release__player`), and the
  news post's `.post__actions`.
- `css/style.css`: "Release" block (`.release__now`, `.release__player`).

The player is `https://bandcamp.com/EmbeddedPlayer/album=2636437201/...` with
`bgcol=333333`, `linkcol=ffffff`, `artwork=none` and `transparent=true` so it
sits on the dark page. The track id and the album page
`https://tandavacult.bandcamp.com/album/what-weve-become-2` (album id
2636437201) come from Bandcamp's album page. The site's tracklist shows
durations only for Featherwolf and The Darker Path.

## Tests

No automated tests (static site; CI only smoke-tests the image). Checked in
Chromium at 1280px and 375px: the player loads and fits, no horizontal scroll,
no console errors from the page.

## History

- Implemented 2026-12-09 with the Featherwolf track player
  (`track=585635729`).
- 2026-12-12: switched to the full-album player after release. Replaced the previous album player
  (`album=1566449103`), whose listing no longer exists on Bandcamp.
