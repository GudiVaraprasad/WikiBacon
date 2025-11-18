from __future__ import annotations
import requests_cache

session = requests_cache.CachedSession(
    cache_name=".wikibacon-cache",
    backend="sqlite",
    expire_after=7*24*60*60,
    allowable_methods=("GET",),
    stale_if_error=True,
)
session.headers.update({
    "User-Agent": "WikiBacon/1.0 (+educational)",
    "Accept-Language": "en",
})
