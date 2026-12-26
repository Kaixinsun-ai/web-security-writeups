import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lab"))

from cache_deception_lab import Cache, Origin


class CacheDeceptionLabTest(unittest.TestCase):
    def test_private_page_leaks_through_static_suffix(self):
        cache = Cache(Origin())
        cache.handle("/my-account/profile.css", session="victim")
        _, headers, body = cache.handle("/my-account/profile.css", session=None)
        self.assertEqual(headers.get("X-Cache"), "hit")
        self.assertIn("lab-only-synthetic-key", body)

    def test_private_no_store_prevents_the_leak(self):
        cache = Cache(Origin(send_private_no_store=True))
        cache.handle("/my-account/profile.css", session="victim")
        _, _, body = cache.handle("/my-account/profile.css", session=None)
        self.assertNotIn("lab-only-synthetic-key", body)
        self.assertIn("Please log in", body)

    def test_account_page_without_suffix_is_not_cached(self):
        cache = Cache(Origin())
        cache.handle("/my-account", session="victim")
        _, _, body = cache.handle("/my-account", session=None)
        self.assertNotIn("lab-only-synthetic-key", body)

    def test_public_static_file_is_cached_normally(self):
        cache = Cache(Origin())
        cache.handle("/robots.txt")
        _, headers, body = cache.handle("/robots.txt")
        self.assertEqual(headers.get("X-Cache"), "hit")
        self.assertIn("User-agent", body)

    def test_logged_out_first_request_caches_only_login_page(self):
        cache = Cache(Origin())
        cache.handle("/my-account/profile.css", session=None)
        _, _, body = cache.handle("/my-account/profile.css", session=None)
        self.assertNotIn("lab-only-synthetic-key", body)


if __name__ == "__main__":
    unittest.main()
