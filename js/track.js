/* Link click tracking, with one delegated listener so links added later are
   covered without tagging each one.

   Umami: every link click sends a `link-click` event with `url` (where it
   goes), `label` (its text, aria-label or image alt), `kind` (anchor,
   internal, outbound or email) and `section` (the id of the section it sits
   in, or header/nav/footer). Links that carry their own `data-umami-event`
   (the listen buttons, the press kit) are skipped here: Umami sends those
   itself, and the weekly report counts them by name. Umami sends with fetch
   keepalive, so the event still goes out when the click navigates away.

   Iron Young: links inside an element with `data-ironyoung-click="<target>"`
   (the listen buttons and the footer social links) are also counted as band
   page clicks for the band set in this script tag's `data-ironyoung-artist`,
   so they show in Iron Young's Band Manager analytics. Only on the hosts in
   `data-domains`, like Umami, so local and preview copies don't count.
   The request is a form-encoded beacon: a simple cross-origin POST that
   needs no CORS preflight (Iron Young's API answers no OPTIONS) and outlives
   the page. */

(() => {
  'use strict';

  const config = document.currentScript ? document.currentScript.dataset : {};
  const domains = (config.domains || '').split(',').map((d) => d.trim()).filter(Boolean);
  const ironYoung = config.ironyoungApi && config.ironyoungArtist && domains.includes(location.hostname)
    ? { url: `${config.ironyoungApi}artist_page_clicks`, artist: config.ironyoungArtist }
    : null;

  const kindOf = (link) => {
    const url = new URL(link.href, location.href);
    if (url.protocol === 'mailto:' || url.protocol === 'tel:') return 'email';
    if (url.origin !== location.origin) return 'outbound';
    if (url.pathname === location.pathname && url.hash) return 'anchor';
    return 'internal';
  };

  const sectionOf = (link) => {
    const area = link.closest('section[id], article[id], nav, header, footer');
    if (!area) return 'page';
    return area.id || area.tagName.toLowerCase();
  };

  // Image-only links (the album cover) fall back to the image's alt text.
  const labelOf = (link) => (link.getAttribute('aria-label') || link.textContent.trim()
    || link.querySelector('img[alt]')?.alt || '')
    .replace(/\s+/g, ' ')
    .slice(0, 100)
    .trim();

  const trackUmami = (link) => {
    if (link.hasAttribute('data-umami-event')) return;
    if (!window.umami || typeof window.umami.track !== 'function') return;
    window.umami.track('link-click', {
      url: link.href.slice(0, 500),
      label: labelOf(link),
      kind: kindOf(link),
      section: sectionOf(link),
    });
  };

  const trackIronYoung = (link) => {
    const group = ironYoung && link.closest('[data-ironyoung-click]');
    if (!group || typeof navigator.sendBeacon !== 'function') return;
    navigator.sendBeacon(ironYoung.url, new URLSearchParams({
      artist_slug: ironYoung.artist,
      target: group.dataset.ironyoungClick,
    }));
  };

  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href]');
    if (!link) return;
    // Counting a click must never get in the way of the link working.
    try { trackUmami(link); } catch (_error) { /* not worth surfacing */ }
    try { trackIronYoung(link); } catch (_error) { /* not worth surfacing */ }
  }, true);
})();
