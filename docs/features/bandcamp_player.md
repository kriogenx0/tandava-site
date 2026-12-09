# Bandcamp player

Lets visitors hear *Featherwolf*, the first song out from *What We've Become*,
on the home page.

## What it does

- **Music section:** the album's full tracklist (11 songs, from the official
  Bandcamp listing), an "Out now: Featherwolf" label and Bandcamp's embedded
  track player under it. "Open on Bandcamp" and the cover link to the album.
- **News post:** a sentence that Featherwolf is streaming, and a "Listen to
  Featherwolf" button that jumps to `#music`.

## Where it lives

- `index.html`: `.release` in `#music` (the `iframe.release__player`), and the
  news post's `.post__actions`.
- `css/style.css`: "Release" block (`.release__now`, `.release__player`).

The player is `https://bandcamp.com/EmbeddedPlayer/track=585635729/...` with
`bgcol=333333`, `linkcol=ffffff`, `artwork=none` and `transparent=true` so it
sits on the dark page. The track id and the album page
`https://tandavacult.bandcamp.com/album/what-weve-become-2` (album id
2636437201) come from Bandcamp's own track and album pages. To switch the
player to the whole album after release, use `album=2636437201` in the iframe
`src`. Only two tracks have durations shown, since the rest aren't out yet.

## Tests

No automated tests (static site; CI only smoke-tests the image). Checked in
Chromium at 1280px and 375px: the player loads and fits, no horizontal scroll,
no console errors from the page.

## History

- Implemented 2026-12-09. Replaced the previous album player
  (`album=1566449103`), whose listing no longer exists on Bandcamp.
