# Web cache deception via path mapping

- **Environment:** PortSwigger Web Security Academy lab,
  "Exploiting path mapping for web cache deception" (Apprentice)
- **Topic:** Web cache deception
- **Status:** Solved (lab returned `{"correct":true}` and showed Solved)
- **Date:** 2026-12-18

## Background

Web cache deception happens when a cache and an origin server disagree about
what a URL refers to. The origin treats the URL as a dynamic, authenticated
page and returns private content. The cache treats the same URL as a static
file, stores the response, and later serves that stored copy to anyone who
asks for the same URL — including people who are not logged in.

The classic trigger is a path that the origin maps to a real page while the
cache keys on a static-looking suffix. If the application uses path mapping
(ignoring everything after the real route), a URL shaped like:

```
/my-account/<something>.css
```

can be handled by the origin as the account page, while the cache sees a
`.css` file and happily stores the response.

## What I did

1. Logged in to the lab with the provided test account and opened the account
   page to confirm it contains private data (the account API key).
2. Requested the account page with a static-looking suffix appended to the
   path, so the origin still served the account page but the URL looked like
   a static asset to the cache.
3. Checked the response headers for cache indicators (for example `X-Cache`)
   to confirm the response was stored by the cache rather than only served
   by the origin.
4. Requested the exact same URL again **without** the session cookie. The
   cached copy of the account page came back, including the private API key.
   That is the proof: private, authenticated content was served to an
   unauthenticated request because the cache had stored it.
5. Submitted the recovered API key to the lab, which marked it solved.

## Why it works

Two components parse the same URL differently:

- The **origin** resolves the path to the account route and ignores the
  trailing static-looking segment (path mapping).
- The **cache** decides cacheability from the file extension and stores the
  response under that URL.

Neither component is "broken" on its own; the vulnerability is the mismatch.
Any authenticated page that can be reached through a URL the cache considers
static is a candidate.

## How to fix it

- Never cache responses for authenticated or personalized pages; send
  `Cache-Control: private, no-store` on them and make the cache honour it.
- Base cache rules on the origin's routing, not only on file extensions.
- Reject or normalize URLs with unexpected extra path segments instead of
  silently mapping them onto real routes.
- Where a CDN is used, verify with a real test: request a private page with a
  static suffix while logged in, then repeat the request logged out and
  confirm nothing private is returned.

## What I took from this lab

The header check matters as much as the payload. Before claiming a cache
issue, I now always confirm two things separately: (1) the cache actually
stored the response, and (2) the stored copy is reachable without the
victim's session. My follow-up investigation notes apply exactly that
discipline: [Reading cache behaviour before exploiting it](02-cache-behaviour-investigation-notes.md).
