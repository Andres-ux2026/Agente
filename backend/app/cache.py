from __future__ import annotations

import time
from collections.abc import Hashable
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class TTLCache(Generic[T]):
    """Simple in-memory cache with optional TTL (time-to-live).

    Thread-safe for a single-threaded async server.  Items expire after
    *ttl_seconds* have elapsed since they were stored.  If *ttl_seconds* is
    ``None`` items never expire.
    """

    def __init__(self, ttl_seconds: float | None = 3600) -> None:
        self._ttl: float | None = ttl_seconds
        self._store: dict[Hashable, tuple[float, T]] = {}

    def get(self, key: Hashable) -> T | None:
        """Return the value for *key* or ``None`` if missing / expired."""
        entry = self._store.get(key)
        if entry is None:
            return None
        timestamp, value = entry
        if self._ttl is not None and (time.monotonic() - timestamp) > self._ttl:
            del self._store[key]
            return None
        return value

    def set(self, key: Hashable, value: T) -> None:
        """Store *value* under *key* with the current timestamp."""
        self._store[key] = (time.monotonic(), value)

    def clear(self) -> None:
        """Remove all entries from the cache."""
        self._store.clear()

    @property
    def size(self) -> int:
        """Return the number of entries currently in the cache."""
        return len(self._store)
