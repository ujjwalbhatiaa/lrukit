"""lrukit: a small LRU cache with optional per-entry TTL, pure Python, no dependencies."""
from collections import OrderedDict
import time


class LRUCache:
    def __init__(self, capacity, ttl=None, clock=time.monotonic):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self.ttl = ttl
        self._clock = clock
        self._data = OrderedDict()  # key -> (value, expires_at or None)
        self.hits = 0
        self.misses = 0

    def _expired(self, expires_at):
        return expires_at is not None and self._clock() >= expires_at

    def get(self, key, default=None):
        item = self._data.get(key)
        if item is None:
            self.misses += 1
            return default
        value, expires_at = item
        if self._expired(expires_at):
            del self._data[key]
            self.misses += 1
            return default
        self._data.move_to_end(key)
        self.hits += 1
        return value

    def put(self, key, value, ttl=None):
        ttl = self.ttl if ttl is None else ttl
        expires_at = None if ttl is None else self._clock() + ttl
        if key in self._data:
            self._data.move_to_end(key)
        self._data[key] = (value, expires_at)
        while len(self._data) > self.capacity:
            self._data.popitem(last=False)

    def delete(self, key):
        return self._data.pop(key, None) is not None

    def purge_expired(self):
        dead = [k for k, (_, e) in self._data.items() if self._expired(e)]
        for k in dead:
            del self._data[k]
        return len(dead)

    def __contains__(self, key):
        item = self._data.get(key)
        return item is not None and not self._expired(item[1])

    def __len__(self):
        return len(self._data)

    def keys(self):
        """Keys from least to most recently used."""
        return list(self._data)

    def hit_rate(self):
        total = self.hits + self.misses
        return self.hits / total if total else 0.0


def cached(capacity=128, ttl=None):
    """Decorator: memoize a function of hashable args with an LRUCache."""
    def wrap(fn):
        cache = LRUCache(capacity, ttl)
        missing = object()

        def inner(*args):
            hit = cache.get(args, missing)
            if hit is not missing:
                return hit
            result = fn(*args)
            cache.put(args, result)
            return result

        inner.cache = cache
        return inner
    return wrap
