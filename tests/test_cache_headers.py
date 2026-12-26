import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "tools")
)

from cache_headers import extract_cache_headers, looks_stored, main


class ExtractCacheHeadersTest(unittest.TestCase):
    def test_keeps_only_cache_headers_case_insensitively(self):
        headers = {
            "Cache-Control": "public, max-age=60",
            "X-Cache": "HIT",
            "Content-Type": "text/html",
            "Set-Cookie": "session=abc",
        }
        self.assertEqual(
            extract_cache_headers(headers),
            {"cache-control": "public, max-age=60", "x-cache": "HIT"},
        )

    def test_empty_when_none_present(self):
        self.assertEqual(extract_cache_headers({"Server": "nginx"}), {})


class LooksStoredTest(unittest.TestCase):
    def test_x_cache_hit(self):
        self.assertTrue(looks_stored({"x-cache": "HIT from cache"}))

    def test_age_header(self):
        self.assertTrue(looks_stored({"age": "42"}))

    def test_public_cache_control(self):
        self.assertTrue(looks_stored({"cache-control": "public, max-age=60"}))

    def test_private_no_store_is_not_stored(self):
        self.assertFalse(
            looks_stored({"cache-control": "private, no-store"})
        )

    def test_no_headers_is_not_stored(self):
        self.assertFalse(looks_stored({}))


class AuthorizationGateTest(unittest.TestCase):
    def test_refuses_without_authorization_flag(self):
        self.assertEqual(main(["https://example.com/"]), 2)

    def test_refuses_non_http_url(self):
        self.assertEqual(
            main(["--i-am-authorized", "ftp://example.com/"]), 2
        )


if __name__ == "__main__":
    unittest.main()
