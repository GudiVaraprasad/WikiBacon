# wikibacon/wiki.py
from __future__ import annotations

import html
import re
import warnings
from functools import lru_cache
from typing import Set
from urllib.parse import unquote

from bs4 import BeautifulSoup
from bs4.builder import XMLParsedAsHTMLWarning

from wikibacon.session import session

# Silence benign BS4 warnings
try:
    from bs4 import MarkupResemblesLocatorWarning, GuessedAtParserWarning
    warnings.filterwarnings("ignore", category=MarkupResemblesLocatorWarning)
    warnings.filterwarnings("ignore", category=GuessedAtParserWarning)
except Exception:
    pass
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

_WIKI = "https://en.wikipedia.org"
_ART = _WIKI + "/wiki/"
_API = _WIKI + "/w/api.php"

# Exclude non-article namespaces (Category:, Help:, File:, etc.)
_namespace_pat = re.compile(r"^[^:]+$")


def canonicalize(title: str) -> str:
    t = html.unescape(title).strip().replace("_", " ")
    if t:
        t = t[0].upper() + t[1:]
    return t


@lru_cache(maxsize=50_000)
def get_links(title: str) -> Set[str]:
    """Return canonical article titles linked from 'title'. Excludes meta namespaces and redlinks."""
    url = _ART + title.replace(" ", "_")
    r = session.get(url, timeout=10)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")

    # Normalize to the final redirected page
    final = r.url
    if final.startswith(_ART):
        title = canonicalize(unquote(final.split("/wiki/")[-1]))

    out: Set[str] = set()
    for a in soup.select("a[href^='/wiki/']"):
        href = a.get("href", "")
        if "redlink=1" in href:
            continue
        path = href.split("?")[0]
        slug = unquote(path.split("/wiki/")[-1])
        if not slug or not _namespace_pat.match(slug):
            continue
        if slug.startswith("Main_Page"):
            continue
        out.add(canonicalize(slug))
    return out


@lru_cache(maxsize=20_000)
def get_backlinks(title: str, cap: int = 800) -> Set[str]:
    """
    Return up to 'cap' pages that link TO 'title' (backlinks) in main namespace.
    Uses MediaWiki API with continuation. Cached.
    """
    out: Set[str] = set()
    params = {
        "action": "query",
        "list": "backlinks",
        "bltitle": title,
        "blnamespace": 0,   # main/article namespace only
        "bllimit": 500,     # API max per page
        "format": "json",
    }
    cont = None
    while True:
        p = dict(params)
        if cont:
            p.update(cont)
        with session.cache_disabled():  # API result changes; avoid sticky bias
            r = session.get(_API, params=p, timeout=10)
        r.raise_for_status()
        data = r.json()
        bl = data.get("query", {}).get("backlinks", [])
        for item in bl:
            t = item.get("title")
            if not t:
                continue
            ct = canonicalize(t)
            if _namespace_pat.match(ct):
                out.add(ct)
                if len(out) >= cap:
                    return out
        cont = data.get("continue")
        if not cont:
            return out
