# lrukit

A small LRU cache with optional TTL, in pure Python with no dependencies.

```python
from lrukit import LRUCache, cached

c = LRUCache(capacity=2, ttl=30)
c.put("a", 1)
c.get("a")          # 1
c.hit_rate()        # 1.0

@cached(capacity=128)
def slow(n):
    return n * n
```

Features: least-recently-used eviction, global or per-entry TTL, `purge_expired()`, hit/miss stats, and a `cached` decorator. The clock is injectable so expiry is easy to test.

Run the tests: `python -m unittest`

MIT licensed.
