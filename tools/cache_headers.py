#!/usr/bin/env python3
"""Report the caching headers of a URL you own or are authorized to test.

Built while studying web cache deception: before claiming a cache stores a
response, record the headers that prove it (Cache-Control, X-Cache, Age,
vendor cache-status headers) across two identical requests, so a first
"miss" and a second "hit" are both visible.

Usage:
    python3 cache_headers.py --i-am-authorized https://example.com/page

The --i-am-authorized flag is required on purpose: only run this against
systems you own, lab environments, or targets covered by a written scope.
No third-party dependencies; Python 3.9+.
"""

import argparse
import sys
import urllib.request

CACHE_HEADERS = (
    "cache-control",
    "x-cache",
    "age",
    "expires",
    "etag",
    "last-modified",
    "vary",
    "cf-cache-status",
    "x-cache-status",
    "x-served-by",
    "x-varnish",
    "via",
)


def extract_cache_headers(headers):
    """Return {lowercase_name: value} for the cache-relevant headers present."""
    found = {}
    for name, value in headers.items():
        key = name.lower()
        if key in CACHE_HEADERS:
            found[key] = value
    return found


def looks_stored(headers):
    """Heuristic: does this header set suggest a shared cache stored it?

    True when a cache reports a hit, an Age is present, or Cache-Control
    explicitly allows shared caching (public / s-maxage). This is an
    observation aid, not proof on its own.
    """
    x_cache = headers.get("x-cache", "").lower()
    if "hit" in x_cache:
        return True
    if headers.get("cf-cache-status", "").upper() == "HIT":
        return True
    if "age" in headers:
        return True
    cache_control = headers.get("cache-control", "").lower()
    if "no-store" in cache_control or "private" in cache_control:
        return False
    return "public" in cache_control or "s-maxage" in cache_control


def fetch(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "cache-headers-check/1.0"}
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status, dict(response.headers.items())
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers.items())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url", help="URL you own or are authorized to test")
    parser.add_argument(
        "--i-am-authorized",
        action="store_true",
        help="confirm the target is yours, a lab, or in a written scope",
    )
    args = parser.parse_args(argv)

    if not args.i_am_authorized:
        print(
            "Refusing to run without --i-am-authorized. Only test systems "
            "you own, labs, or targets in a written scope.",
            file=sys.stderr,
        )
        return 2
    if not args.url.startswith(("http://", "https://")):
        print("URL must start with http:// or https://", file=sys.stderr)
        return 2

    for attempt in (1, 2):
        status, headers = fetch(args.url)
        cache_headers = extract_cache_headers(headers)
        print(f"Request {attempt}: HTTP {status}")
        if cache_headers:
            for name in sorted(cache_headers):
                print(f"  {name}: {cache_headers[name]}")
        else:
            print("  (no cache headers present)")
        print(f"  looks stored by a shared cache: {looks_stored(cache_headers)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
