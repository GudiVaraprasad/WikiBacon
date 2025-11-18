# wikibacon/random_page.py
from __future__ import annotations

import random
from typing import Iterable, Optional, Set

from wikibacon.session import session
from wikibacon.wiki import canonicalize

_API = "https://en.wikipedia.org/w/api.php"


def _api_random_title() -> Optional[str]:
    """Get one truly random article title from Wikipedia's main namespace (0)."""
    with session.cache_disabled():  # bypass cache to avoid bias
        r = session.get(
            _API,
            params={
                "action": "query",
                "list": "random",
                "rnnamespace": 0,  # main/article namespace only
                "rnlimit": 1,
                "format": "json",
            },
            timeout=10,
        )
    r.raise_for_status()
    data = r.json()
    try:
        return canonicalize(data["query"]["random"][0]["title"])
    except Exception:
        return None


def get_random_title(avoid: Optional[Iterable[str]] = None, attempts: int = 7) -> str:
    """
    Return a random, canonicalized article title.
    - Skips caller 'avoid' titles.
    - Skips known-biased 'Python (programming language)'.
    - Skips disambiguation pages.
    Falls back to a neutral pool if the API misbehaves.
    """
    avoid_set: Set[str] = {canonicalize(a) for a in (avoid or [])}
    avoid_set.add(canonicalize("Python (programming language)"))

    for _ in range(attempts):
        t = _api_random_title()
        if not t:
            continue
        if t in avoid_set:
            continue
        if t.endswith("(disambiguation)"):
            continue
        return t

    return random.choice(
        [
            "Apple",
            "Jet engine",
            "Second French Republic",
            "Quantum mechanics",
            "Jazz",
        ]
    )
