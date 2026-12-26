#!/usr/bin/env python3
"""A local, self-contained web cache deception simulator.

This models, in plain Python, the exact mismatch behind the vulnerability
class from my PortSwigger writeup:

- The ORIGIN uses path mapping: /my-account/anything.css is still routed to
  the account page, and returns private content when a session is present.
- The CACHE decides cacheability from the file extension: a .css URL looks
  static, so the response is stored and later served to anyone, session or
  not.

Running the demo shows private content leaking to an unauthenticated
request, then shows the fix: when the origin marks the account page
`Cache-Control: private, no-store` and the cache honours it, nothing is
stored and the leak disappears.

Everything runs locally with synthetic data. No network, no third-party
dependencies. Python 3.9+.

    python3 cache_deception_lab.py
"""

STATIC_EXTENSIONS = (".css", ".js", ".png", ".jpg", ".ico", ".txt")

ACCOUNT_PAGE = "My account\nAPI key: lab-only-synthetic-key-12345"
LOGIN_PAGE = "Please log in"


class Origin:
    """The application server, with path mapping and optional safe headers."""

    def __init__(self, send_private_no_store=False):
        self.send_private_no_store = send_private_no_store

    def handle(self, path, session=None):
        # Path mapping: extra segments after the real route are ignored.
        route = "/" + path.strip("/").split("/")[0] if path.strip("/") else "/"
        if route == "/my-account":
            headers = {}
            if self.send_private_no_store:
                headers["Cache-Control"] = "private, no-store"
            body = ACCOUNT_PAGE if session else LOGIN_PAGE
            return 200, headers, body
        if path == "/robots.txt":
            return 200, {"Cache-Control": "public, max-age=3600"}, "User-agent: *"
        return 404, {}, "Not found"


class Cache:
    """A shared cache that keys on the full path and trusts extensions."""

    def __init__(self, origin):
        self.origin = origin
        self.store = {}

    def _cacheable(self, path, headers):
        cache_control = headers.get("Cache-Control", "").lower()
        if "no-store" in cache_control or "private" in cache_control:
            return False
        return path.endswith(STATIC_EXTENSIONS)

    def handle(self, path, session=None):
        if path in self.store:
            return 200, {"X-Cache": "hit"}, self.store[path]
        status, headers, body = self.origin.handle(path, session=session)
        if status == 200 and self._cacheable(path, headers):
            self.store[path] = body
            headers = {**headers, "X-Cache": "miss"}
        return status, headers, body


def run_demo(send_private_no_store):
    origin = Origin(send_private_no_store=send_private_no_store)
    cache = Cache(origin)
    label = "WITH fix (private, no-store)" if send_private_no_store else "VULNERABLE"
    print(f"--- {label} ---")

    status, headers, body = cache.handle(
        "/my-account/profile.css", session="victim-session"
    )
    print(f"1. Victim (logged in)  GET /my-account/profile.css -> {status} {headers}")
    print(f"   body: {body.splitlines()[0]}")

    status, headers, body = cache.handle("/my-account/profile.css", session=None)
    leaked = "lab-only-synthetic-key" in body
    print(f"2. Attacker (no session) GET same URL          -> {status} {headers}")
    print(f"   body: {body.splitlines()[0]}")
    print(f"   private API key leaked: {leaked}")
    print()
    return leaked


if __name__ == "__main__":
    vulnerable_leak = run_demo(send_private_no_store=False)
    fixed_leak = run_demo(send_private_no_store=True)
    print(f"Summary: vulnerable config leaked={vulnerable_leak}, "
          f"fixed config leaked={fixed_leak}")
