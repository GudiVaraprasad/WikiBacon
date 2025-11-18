# wiki.py
from __future__ import annotations

import warnings
from dataclasses import dataclass
from typing import List

# Suppress benign BeautifulSoup warnings (the 'wikipedia' package triggers these)
try:
    from bs4 import MarkupResemblesLocatorWarning, GuessedAtParserWarning
    from bs4.builder import XMLParsedAsHTMLWarning
    warnings.filterwarnings("ignore", category=MarkupResemblesLocatorWarning)
    warnings.filterwarnings("ignore", category=GuessedAtParserWarning)
    warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
except Exception:
    pass

# Cache all HTTP used by the 'wikipedia' package (reduces API calls)
import requests_cache
requests_cache.install_cache(
    cache_name=".wikibacon-cache",
    backend="sqlite",
    expire_after=7 * 24 * 60 * 60,
    allowable_methods=("GET",),
)

import wikipedia
from wikipedia.exceptions import DisambiguationError, PageError

from wikibacon.search import find_path as _find_path, verify_path as _verify_path


@dataclass
class SimplePage:
    title: str
    summary: str


def get_page(name: str) -> SimplePage:
    """Return a page-like object with .title and .summary."""
    try:
        page = wikipedia.page(name, auto_suggest=True, redirect=True, preload=False)
    except DisambiguationError as e:
        # Choose the first suggested option deterministically
        choice = e.options[0]
        page = wikipedia.page(choice, auto_suggest=False, redirect=True, preload=False)
    except PageError:
        # Fallback to a truly random page
        from wikibacon.random_page import get_random_title
        alt = get_random_title()
        page = wikipedia.page(alt, auto_suggest=False, redirect=True, preload=False)

    # Robust summary retrieval
    try:
        summary = page.summary or ""
    except Exception:
        try:
            summary = wikipedia.summary(page.title, sentences=5, auto_suggest=False, redirect=True)
        except Exception:
            summary = "No summary available."

    return SimplePage(title=page.title, summary=summary)


def _title(x) -> str:
    return getattr(x, "title", str(x))


def find_short_path(start_page, end_page) -> List[str]:
    s, d = _title(start_page), _title(end_page)
    path = _find_path(s, d, timeout=35.0, max_workers=16)
    if not path or not _verify_path(path):
        return [s, d]  # fallback if no path within budget
    return path
