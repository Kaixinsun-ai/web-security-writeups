# Reading cache behaviour before exploiting it

- **Environment:** PortSwigger Web Security Academy labs on web cache
  deception (Practitioner and Expert levels)
- **Topic:** Web cache deception, cache-behaviour investigation
- **Status:** In progress — these labs are **not** solved yet. This note
  records the investigation method and what the evidence actually showed,
  including a correction to an early wrong conclusion.
- **Date:** 2026-12-18

## The problem with jumping to the payload

After solving the Apprentice path-mapping lab
([writeup 1](01-web-cache-deception-path-mapping.md)), I moved to harder
variants where the cache rules are stricter: delimiter-based tricks and
exact-match cache rules. In these labs, guessing suffixes blindly wastes
time. The reliable order of work is:

1. **Map what the cache stores.** Request known static files
   (`/favicon.ico`, `/robots.txt`) and dynamic pages (`/my-account`) and
   compare their response headers.
2. **Separate "cached" from "cacheable-looking".** A response is only proven
   cached when a header such as `X-Cache: hit` appears on a repeat request,
   or when content is served without the session that produced it.
3. **Only then** try to make a private page land in the cache.

## What the evidence showed

Working in the browser's developer tools on the Expert lab
("Exploiting exact-match cache rules for web cache deception"):

- `robots.txt` responses carried an `x-cache` header and showed **hit** on
  repeat requests — the cache was storing that file.
- `favicon.ico` also carried cache headers, with **miss** observed on a
  later check.
- The `my-account` page itself carried **no** `x-cache` header. The account
  page was not being cached as-is.

## A correction worth publishing

My first reading of that evidence was wrong: I initially concluded the
account page had been cached. It had not. The `hit` belonged to the
`robots.txt` file itself, not to any private content. Catching that
distinction — *which response* the cache header belongs to — is the whole
skill in this vulnerability class. A cache hit on a public file proves
nothing about private data.

## Method I now follow for cache work

- Record, per URL: status code, `Cache-Control`, `X-Cache` / `Age` /
  vendor cache headers, and whether the request carried a session cookie.
- Repeat each request at least twice; first responses are usually misses.
- Treat "no cache header on the private page" as the baseline that a bypass
  has to change, and verify any claimed bypass with a logged-out request.
- Write down negative results too. Knowing the account page is *not* cached
  by default narrows the search to the delimiter/normalization behaviour the
  harder labs are built around.

The small utility in [`tools/cache_headers.py`](../tools/cache_headers.py)
automates the header-recording part of this method for URLs I own or am
authorized to test.
