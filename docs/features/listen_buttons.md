# Listen buttons

The hero's call to action now that *What We've Become* is out: one button per
streaming service, so people find the one they use at a glance.

## What it does

- **Hero:** "What We've Become · Out now", then three buttons: Listen on
  Bandcamp, Listen on Spotify and Listen on Apple Music. Each shows the
  platform's own logo in its brand colour (Bandcamp aqua `#1da0c3`, Spotify
  green `#1ed760`, Apple Music red `#fa243c`) on the site's dark button.
  Side by side on wide screens, stacked on phones.
- **News post:** "Listen to the album" jumps to the full-album player in
  `#music` (see [bandcamp_player.md](bandcamp_player.md)).
- Each click is an Umami `listen-click` event with `platform`
  (`bandcamp`, `spotify`, `apple-music`) and `location` (`hero`); see
  [analytics.md](analytics.md).

## Where it lives

- `index.html`: `.hero__release` and `ul.listen` in the hero (inline SVG
  logos), and the album's `MusicAlbum` JSON-LD (Bandcamp URL, Apple Music and
  Spotify in `sameAs`, `InStock` offer).
- `css/style.css`: "Listen buttons" block.

Links:

- Bandcamp: https://tandavacult.bandcamp.com/album/what-weve-become-2
- Spotify: https://open.spotify.com/album/430LXmYdgHrUcjhCYURuxT (from Alex)
- Apple Music: https://music.apple.com/us/album/what-weve-become/6843705940

The logo paths are from Simple Icons (CC0). They're the platforms'
trademarks, used only to link to the album on that platform.

## Tests

`make test` checks every link on the page resolves. Checked in Chromium at
1440px and on an iPhone 13 viewport on 2026-12-12: buttons fit with no
horizontal scroll, no console errors.

## History

- Implemented 2026-12-09 as the Apple Music pre-order button and a release
  countdown, which switched itself to "Listen on Apple Music" at release.
- 2026-12-12: replaced by the three listen buttons; countdown and pre-order
  event (`preorder-apple-music`) removed.
