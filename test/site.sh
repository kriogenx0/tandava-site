#!/usr/bin/env bash
# Checks a running copy of the site (`make test` starts one in Docker):
# status codes, redirects, the 404 page, the sitemap, and every link and
# asset the pages reference. Usage: test/site.sh http://localhost:8080
set -uo pipefail

BASE="${1:?usage: test/site.sh BASE_URL}"
BASE="${BASE%/}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fails=0
warns=0

pass() { printf '  ok    %s\n' "$*"; }
fail() { printf '  FAIL  %s\n' "$*"; fails=$((fails + 1)); }
warn() { printf '  warn  %s\n' "$*"; warns=$((warns + 1)); }

# status <url> -> HTTP status code, without following redirects
status() { curl -s -o /dev/null -w '%{http_code}' --max-time 20 "$1"; }

expect() {
  local want="$1" path="$2" got
  got="$(status "$BASE$path")"
  if [ "$got" = "$want" ]; then pass "$want $path"; else fail "$path returned $got, expected $want"; fi
}

echo "Pages and root files"
for path in / /privacy /robots.txt /llms.txt /sitemap.xml /manifest.json /favicon.ico; do
  expect 200 "$path"
done

echo "Redirects and errors"
expect 301 /privacy.html
expect 404 /no-such-page
if curl -s "$BASE/no-such-page" | grep -q 'href="/"'; then pass "404 page links home"; else fail "404 page has no link home"; fi
expect 404 /404.html

# Every href/src/srcset/url() in the served pages and the stylesheet,
# with HTML comments removed (they hold example markup).
refs() {
  sed -e ':a' -e 's/<!--.*-->//g' -e '/<!--/{N;ba' -e '}' |
    grep -oE '(href|src|srcset)="[^"]*"|url\([^)]*\)' |
    sed -E 's/^(href|src|srcset)="//; s/"$//; s/^url\(["'"'"']?//; s/["'"'"']?\)$//' |
    grep -v '^data:' | tr ',' '\n' | sed -E 's/^ +//; s/ [0-9]+[wx]$//'
}

page_refs="$(for p in / /privacy /no-such-page; do curl -s "$BASE$p" | refs; done)"
css_refs="$(curl -s "$BASE/css/style.css" | refs | sed 's#^\.\./#/#')"

echo "Internal links and assets"
for ref in $( (echo "$page_refs"; echo "$css_refs") | grep -vE '^(https?:|mailto:|#|data:|/epk$|$)' | sort -u); do
  case "$ref" in /*) path="$ref" ;; *) path="/$ref" ;; esac
  path="${path%%#*}"
  expect 200 "$path"
done

echo "Sitemap"
for loc in $(curl -s "$BASE/sitemap.xml" | grep -oE '<(loc|image:loc)>[^<]+' | sed -E 's/<[^>]+>//'); do
  path="/${loc#https://tandavacult.com/}"
  expect 200 "$path"
done
# Every indexable page is listed, so the sitemap can't drift from the pages.
for file in "$HERE"/*.html; do
  name="$(basename "$file" .html)"
  grep -q 'name="robots" content="noindex' "$file" && continue
  [ "$name" = index ] && url="https://tandavacult.com/" || url="https://tandavacult.com/$name"
  if curl -s "$BASE/sitemap.xml" | grep -q "<loc>$url</loc>"; then pass "sitemap lists $url"; else fail "sitemap is missing $url"; fi
done

# Booking form (deploy/booking.js). Test runs have no Resend key, so a valid
# inquiry gets 503 and no email is sent.
echo "Booking form"
post() {
  curl -s -o /dev/null -w '%{http_code}' --max-time 20 -X POST "$@" "$BASE/api/booking"
}
check() {
  local want="$1" what="$2" got; shift 2
  got="$(post "$@")"
  if [ "$got" = "$want" ]; then pass "$want $what"; else fail "$what returned $got, expected $want"; fi
}
json=(-H 'Content-Type: application/json')
valid='{"name":"Pat Promoter","email":"pat@example.com","date":"March 14","venue":"Somewhere, Oakland","message":"Would love to have you open our show."}'
expect 403 /api/booking
check 415 "form-encoded post" --data 'name=x'
check 400 "bad JSON" "${json[@]}" --data 'nope'
check 400 "missing name" "${json[@]}" --data '{"email":"pat@example.com","message":"Would love to have you."}'
check 400 "invalid email" "${json[@]}" --data '{"name":"Pat","email":"nope","message":"Would love to have you."}'
check 200 "honeypot filled" "${json[@]}" --data '{"name":"Bot","email":"bot@example.com","message":"buy things now","website":"spam"}'
check 503 "valid inquiry without a Resend key" "${json[@]}" --data "$valid"
check 413 "oversized body" "${json[@]}" --data "{\"message\":\"$(head -c 20000 /dev/zero | tr '\0' a)\"}"
if curl -s -X POST "${json[@]}" --data '{}' "$BASE/api/booking" | grep -q '"field":"name"'; then
  pass "errors come back as JSON naming the field"; else fail "error response has no JSON field"; fi
if curl -s "$BASE/" | grep -q 'tandavacult@'; then fail "booking address is in the page"; else pass "booking address stays out of the page"; fi

echo "Press kit"
expect 302 /epk

# Outbound links: a 404/410 or no answer fails. Big sites often refuse
# scripted requests (403, 429), so other errors only warn.
if [ -z "${SKIP_OUTBOUND:-}" ]; then
  echo "Outbound links"
  for url in $(echo "$page_refs" | grep -E '^https?://' | grep -vE '^https?://(tandavacult\.com|analytics\.homecloud\.one)' | sort -u); do
    code="$(curl -sL -o /dev/null -w '%{http_code}' --max-time 20 -A 'Mozilla/5.0 (link check)' "$url")"
    case "$code" in
      2??) pass "$code $url" ;;
      404|410|000) fail "$url returned $code" ;;
      *) warn "$url returned $code" ;;
    esac
  done
fi

echo
if [ "$fails" -gt 0 ]; then echo "$fails check(s) failed, $warns warning(s)"; exit 1; fi
echo "All checks passed ($warns warning(s))"
