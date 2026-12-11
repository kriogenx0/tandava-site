/* Link click tracking.
   One delegated listener sends a Umami `link-click` event for every link
   clicked on the page, so links added later are tracked without tagging
   each one. Event data: `url` (where it goes), `label` (its text or
   aria-label), `kind` (anchor, internal, outbound or email) and `section`
   (the id of the section it sits in, or header/nav/footer).

   Links that already carry their own `data-umami-event` (the pre-order
   buttons) are skipped here: Umami sends those itself, and the weekly
   report counts them by name.

   Umami sends with fetch keepalive, so the event still goes out when the
   click navigates away. When the Umami script is blocked or the page isn't
   served from tandavacult.com, `umami.track` is missing or sends nothing. */

(() => {
  'use strict';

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

  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href]');
    if (!link || link.hasAttribute('data-umami-event')) return;
    if (!window.umami || typeof window.umami.track !== 'function') return;

    try {
      window.umami.track('link-click', {
        url: link.href.slice(0, 500),
        label: labelOf(link),
        kind: kindOf(link),
        section: sectionOf(link),
      });
    } catch (_error) {
      // Counting a click must never get in the way of the link working.
    }
  }, true);
})();
