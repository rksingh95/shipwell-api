import unittest

from shipwell.cache import TTLCache


class CacheTests(unittest.TestCase):
    def test_hit_and_miss_counters(self):
        cache = TTLCache()
        self.assertIsNone(cache.get("a"))
        cache.set("a", 1)
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual((cache.hits, cache.misses), (1, 1))

    def test_entries_expire(self):
        now = [0.0]
        cache = TTLCache(ttl_seconds=10, clock=lambda: now[0])
        cache.set("a", 1)
        now[0] = 11
        self.assertIsNone(cache.get("a"))

    def test_invalidate_and_clear(self):
        cache = TTLCache()
        cache.set("a", 1)
        cache.set("b", 2)
        cache.invalidate("a")
        self.assertIsNone(cache.get("a"))
        cache.clear()
        self.assertIsNone(cache.get("b"))


if __name__ == "__main__":
    unittest.main()
