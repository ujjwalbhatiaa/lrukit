import unittest
from lrukit import LRUCache, cached


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class TestLRU(unittest.TestCase):
    def test_evicts_least_recent(self):
        c = LRUCache(2)
        c.put("a", 1); c.put("b", 2)
        c.get("a")
        c.put("c", 3)
        self.assertNotIn("b", c)
        self.assertEqual(c.keys(), ["a", "c"])

    def test_ttl_expiry(self):
        clk = Clock()
        c = LRUCache(2, ttl=5, clock=clk)
        c.put("a", 1)
        clk.t = 4.9
        self.assertEqual(c.get("a"), 1)
        clk.t = 5.0
        self.assertIsNone(c.get("a"))

    def test_per_entry_ttl_and_purge(self):
        clk = Clock()
        c = LRUCache(3, clock=clk)
        c.put("a", 1, ttl=1); c.put("b", 2)
        clk.t = 2
        self.assertEqual(c.purge_expired(), 1)
        self.assertEqual(len(c), 1)

    def test_stats(self):
        c = LRUCache(1)
        c.put("a", 1)
        c.get("a"); c.get("z")
        self.assertEqual(c.hit_rate(), 0.5)

    def test_bad_capacity(self):
        with self.assertRaises(ValueError):
            LRUCache(0)

    def test_cached_decorator(self):
        calls = []

        @cached(capacity=2)
        def sq(x):
            calls.append(x)
            return x * x

        self.assertEqual((sq(3), sq(3)), (9, 9))
        self.assertEqual(calls, [3])


if __name__ == "__main__":
    unittest.main()
