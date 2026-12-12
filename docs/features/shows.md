# Shows

The Shows section of the home page (`#shows` in `index.html`).

## What it does

- Lists upcoming shows, soonest first, as `<ul class="shows">`: date, venue
  (linked to the venue's website), street address and city (linked to
  Google Maps) and an optional Tickets button. On phones each show stacks into one
  column.
- Each show also has a JSON-LD `MusicEvent` in `<head>` (date, venue with
  street address, the band as performer), so search engines can show it.
- With no shows, the list is replaced by the "No dates announced yet"
  paragraph (`.shows__none`). The HTML comment above the section explains
  both.
- `llms.txt` lists the shows too.

## Current shows

- Friday, January 29, 2027: Fireside Lounge, 1453 Webster St, Alameda, CA
  94501 (https://www.thefiresidelounge.com/). No start time or ticket link yet; add them to the list and the
  `MusicEvent` (`startDate` with a time, an `offers` URL) when known.

## Known limits

- Past shows aren't hidden automatically; remove them by hand from the list,
  the JSON-LD and `llms.txt`.

## History

- Implemented 2026-12-09 with the Fireside Lounge show.
- 2026-12-12: venue and address links added.
