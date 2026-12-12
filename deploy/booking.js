// Booking form: POST /api/booking with
//   {"name", "email", "date", "venue", "message", "website"}
// emails the inquiry to the band through Resend, with the sender's address as
// Reply-To. Runs inside nginx (njs), so the site stays a single nginx
// container and neither the Resend key nor the band's address ever reaches
// the browser. See docs/features/booking.md.
//
// Runtime variables (passed through by the `env` lines in
// deploy/nginx-main.conf; set in Coolify, never in the repo):
//   RESEND_API_KEY  Resend key allowed to send from BOOKING_FROM's domain
//   BOOKING_TO      where inquiries go
//   BOOKING_FROM    optional sender (default below)
// Without RESEND_API_KEY or BOOKING_TO it answers 503, so local and CI runs
// never send email.

const EMAIL = /^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[^\s@<>()",;:]{2,}$/;
const DEFAULT_FROM = 'TANDAVA▼ Booking <info@ironyoung.com>';
const LIMITS = { name: 120, email: 254, date: 80, venue: 160, message: 4000 };

function reply(r, status, message, field) {
  r.headersOut['Content-Type'] = 'application/json';
  r.headersOut['Cache-Control'] = 'no-store';
  r.return(status, JSON.stringify(field ? { message, field } : { message }));
}

// Trims a field to a string; null when it isn't a string or is too long.
function clean(value, max) {
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') return null;
  const text = value.replace(/\r\n?/g, '\n').trim();
  return text.length <= max ? text : null;
}

// One line, for the subject and headers.
function oneLine(text) {
  return text.replace(/\s+/g, ' ');
}

// Returns {fields} or {error, field}.
function validate(body) {
  const out = {};
  const keys = Object.keys(LIMITS);
  for (let i = 0; i < keys.length; i++) {
    const key = keys[i];
    const value = clean(body[key], LIMITS[key]);
    if (value === null) return { error: `That ${key} is too long.`, field: key };
    out[key] = value;
  }
  if (!out.name) return { error: 'Enter your name.', field: 'name' };
  out.email = out.email.toLowerCase();
  if (!EMAIL.test(out.email)) return { error: 'Enter a valid email address.', field: 'email' };
  if (out.message.length < 10) return { error: 'Tell us a little about the show.', field: 'message' };
  return { fields: out };
}

function emailText(f) {
  return [
    'New booking inquiry from tandavacult.com',
    '',
    `Name: ${oneLine(f.name)}`,
    `Email: ${f.email}`,
    `Date: ${oneLine(f.date) || '(not given)'}`,
    `Venue / city: ${oneLine(f.venue) || '(not given)'}`,
    '',
    f.message,
    '',
    'Reply to this email to answer them directly.',
  ].join('\n');
}

async function booking(r) {
  // A JSON content type means a cross-site page can't post here without a
  // CORS preflight, which this endpoint never approves.
  if (!/^application\/json\b/i.test(r.headersIn['Content-Type'] || '')) {
    return reply(r, 415, 'Send the inquiry as JSON.');
  }

  let body;
  try {
    body = JSON.parse(r.requestText || '');
  } catch (e) {
    return reply(r, 400, 'Something went wrong with the form. Please try again.');
  }
  if (!body || typeof body !== 'object') return reply(r, 400, 'Something went wrong with the form. Please try again.');

  // Honeypot: people never see or fill the "website" field; bots often do.
  // Pretend it worked so they don't retry.
  if (body.website) return reply(r, 200, "Thanks, we got it. We'll be in touch.");

  const checked = validate(body);
  if (checked.error) return reply(r, 400, checked.error, checked.field);
  const f = checked.fields;

  const key = process.env.RESEND_API_KEY;
  const to = process.env.BOOKING_TO;
  if (!key || !to) {
    r.error('booking: RESEND_API_KEY or BOOKING_TO is not set');
    return reply(r, 503, "The booking form isn't available right now. Please try again later.");
  }

  try {
    const res = await ngx.fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${key}`,
        'Content-Type': 'application/json',
        'User-Agent': 'tandavacult.com booking form',
      },
      body: JSON.stringify({
        from: process.env.BOOKING_FROM || DEFAULT_FROM,
        to: to.split(',').map((a) => a.trim()).filter(Boolean),
        reply_to: f.email,
        subject: `Booking inquiry: ${oneLine(f.name)}${f.date ? `, ${oneLine(f.date)}` : ''}`.slice(0, 200),
        text: emailText(f),
      }),
    });
    if (res.ok) return reply(r, 200, "Thanks, we got it. We'll be in touch.");
    const text = await res.text();
    r.error(`booking: Resend answered ${res.status}: ${text.slice(0, 300)}`);
  } catch (e) {
    r.error(`booking: Resend request failed: ${e}`);
  }
  return reply(r, 502, "Couldn't send that just now. Please try again in a minute.");
}

export default { booking, validate };
