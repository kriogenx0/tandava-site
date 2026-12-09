// Newsletter signup: POST /api/subscribe with {"email": "...", "website": ""}
// adds the address to the TANDAVA▼ newsletter segment in Resend. Runs inside
// nginx (njs), so the site stays a single nginx container and the Resend key
// never reaches the browser. See docs/features/newsletter.md.
//
// Needs RESEND_API_KEY and RESEND_SEGMENT_ID at runtime (passed through by the
// `env` lines in deploy/nginx-main.conf). Without them it answers 503, so
// local and CI runs never touch Resend.

const EMAIL = /^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[^\s@<>()",;:]{2,}$/;

function reply(r, status, message) {
  r.headersOut['Content-Type'] = 'application/json';
  r.headersOut['Cache-Control'] = 'no-store';
  r.return(status, JSON.stringify({ message }));
}

// Returns the cleaned address or null.
function cleanEmail(value) {
  if (typeof value !== 'string') return null;
  const email = value.trim().toLowerCase();
  return email.length <= 254 && EMAIL.test(email) ? email : null;
}

async function subscribe(r) {
  // A JSON content type means a cross-site page can't post here without a
  // CORS preflight, which this endpoint never approves.
  if (!/^application\/json\b/i.test(r.headersIn['Content-Type'] || '')) {
    return reply(r, 415, 'Send the signup as JSON.');
  }

  let body;
  try {
    body = JSON.parse(r.requestText || '');
  } catch (e) {
    return reply(r, 400, 'Enter a valid email address.');
  }
  if (!body || typeof body !== 'object') return reply(r, 400, 'Enter a valid email address.');

  // Honeypot: people never see or fill the "website" field; bots often do.
  // Pretend it worked so they don't retry.
  if (body.website) return reply(r, 200, "You're on the list.");

  const email = cleanEmail(body.email);
  if (!email) return reply(r, 400, 'Enter a valid email address.');

  const key = process.env.RESEND_API_KEY;
  const segment = process.env.RESEND_SEGMENT_ID;
  if (!key || !segment) {
    r.error('newsletter: RESEND_API_KEY or RESEND_SEGMENT_ID is not set');
    return reply(r, 503, "Signup isn't available right now. Please try again later.");
  }

  // Creating a contact that already exists is accepted by Resend and adds it
  // to the segment, so a repeat signup is harmless. `unsubscribed` is left
  // alone: it is account-wide in Resend and shared with other lists.
  try {
    const res = await ngx.fetch('https://api.resend.com/contacts', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${key}`,
        'Content-Type': 'application/json',
        'User-Agent': 'tandavacult.com newsletter',
      },
      body: JSON.stringify({ email, segments: [{ id: segment }] }),
    });
    if (res.ok) return reply(r, 200, "You're on the list.");
    const text = await res.text();
    r.error(`newsletter: Resend answered ${res.status}: ${text.slice(0, 300)}`);
    if (res.status === 422) return reply(r, 400, 'Enter a valid email address.');
  } catch (e) {
    r.error(`newsletter: Resend request failed: ${e}`);
  }
  return reply(r, 502, "Couldn't sign you up just now. Please try again in a minute.");
}

export default { subscribe, cleanEmail };
