# Reproducing web cache deception locally, and proving the fix

- **Environment:** my own local simulator
  ([`lab/cache_deception_lab.py`](../lab/cache_deception_lab.py)), synthetic
  data only, no network
- **Topic:** Web cache deception — reproduction and remediation verification
- **Status:** Complete, with automated tests
  ([`tests/test_cache_deception_lab.py`](../tests/test_cache_deception_lab.py))

## Why build a simulator

Solving a lab proves I can follow the attack once. Rebuilding the vulnerable
system myself proves I understand *why* it works, and lets me verify the fix
with tests instead of assertions. The simulator models the two components
whose disagreement creates the bug:

- **Origin** — uses path mapping: `/my-account/profile.css` is routed to the
  account page, ignoring the trailing segment. With a session it returns the
  private page (containing a synthetic API key); without one, a login page.
- **Cache** — decides cacheability from the file extension. A `.css` URL
  looks static, so the response is stored under the full path and served to
  later requests regardless of session.

## Reproduction

```
--- VULNERABLE ---
1. Victim (logged in)  GET /my-account/profile.css -> 200 {'X-Cache': 'miss'}
   body: My account
2. Attacker (no session) GET same URL          -> 200 {'X-Cache': 'hit'}
   body: My account
   private API key leaked: True
```

The second request carries no session, yet receives the victim's account
page from the cache — the same evidence pattern as the Academy lab in
[writeup 1](01-web-cache-deception-path-mapping.md): first a `miss` that
stores, then a `hit` that leaks.

## The fix, verified

Marking the account page `Cache-Control: private, no-store` and having the
cache honour it removes the leak while normal static caching keeps working:

```
--- WITH fix (private, no-store) ---
1. Victim (logged in)  GET /my-account/profile.css -> 200 {'Cache-Control': 'private, no-store'}
   body: My account
2. Attacker (no session) GET same URL          -> 200 {'Cache-Control': 'private, no-store'}
   body: Please log in
   private API key leaked: False
```

The test suite pins down five behaviours: the leak in the vulnerable
configuration, no leak with the fix, the plain account URL never being
cached, a public static file (`robots.txt`) still caching normally, and a
logged-out first request caching only the login page. That last case matters
in real assessments: whoever primes the cache first decides what gets
stored, which is why cache-deception reports must state the priming order.

## Defensive takeaways

1. Authenticated responses must carry `Cache-Control: private, no-store`,
   and the CDN/cache must be configured to respect it — test this, do not
   assume it.
2. Cache rules keyed only on file extensions are unsafe when the origin
   does path mapping or ignores extra path segments.
3. The reliable detection sequence is: prime as the victim, re-request
   logged out, and compare. A cache `hit` on a public file alone proves
   nothing about private data (see
   [investigation notes](02-cache-behaviour-investigation-notes.md)).
