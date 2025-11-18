# wikibacon/search.py
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import islice
from typing import Dict, Iterable, List, Optional, Set

from wikibacon.wiki import get_links, get_backlinks, canonicalize

# Tuning knobs
FORWARD_DEGREE_CAP = 400     # max outgoing links per expanded node
BACKLINK_DEGREE_CAP = 400    # max backlinks per expanded node
FRONTIER_CAP = 8000          # cap per-level growth (beam)
TIMEOUT_GRACE = 0.5          # seconds, check time frequently


def _expand_map(func, nodes: Iterable[str], max_workers: int) -> Dict[str, Set[str]]:
    """Concurrent expansion for nodes -> neighbors map."""
    out: Dict[str, Set[str]] = {}
    batch = list(nodes)
    if not batch:
        return out
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = {ex.submit(func, n): n for n in batch}
        for fut in as_completed(futs):
            n = futs[fut]
            try:
                out[n] = fut.result()
            except Exception:
                out[n] = set()
    return out


def _cap_set(s: Set[str], k: int) -> Set[str]:
    if len(s) <= k:
        return s
    return set(islice(s, k))


def _reconstruct_forward(par_f: Dict[str, Optional[str]], meet: str) -> List[str]:
    left: List[str] = []
    cur: Optional[str] = meet
    while cur is not None:
        left.append(cur)
        cur = par_f.get(cur)
    left.reverse()
    return left


def _reconstruct_backward(par_b_next: Dict[str, Optional[str]], meet: str) -> List[str]:
    """par_b_next[x] = next node along the forward path toward dest (starting from x)."""
    right: List[str] = []
    cur: Optional[str] = par_b_next.get(meet)
    while cur is not None:
        right.append(cur)
        cur = par_b_next.get(cur)
    return right


def find_path(
    start: str,
    dest: str,
    *,
    timeout: float = 35.0,
    max_expansions: int = 35_000,
    max_workers: int = 16,
    max_depth: int = 6,
) -> Optional[List[str]]:
    s = canonicalize(start)
    d = canonicalize(dest)
    if s == d:
        return [s]

    # Quick direct edge check
    if d in get_links(s):
        return [s, d]

    par_f: Dict[str, Optional[str]] = {s: None}
    par_b_next: Dict[str, Optional[str]] = {d: None}  # x -> next toward d
    frontier_f: Set[str] = {s}
    frontier_b: Set[str] = {d}
    visited_f: Set[str] = {s}
    visited_b: Set[str] = {d}

    expansions = 0
    t0 = time.monotonic()

    for _depth in range(1, max_depth + 1):
        # Timeout?
        if time.monotonic() - t0 > timeout - TIMEOUT_GRACE:
            return None

        # Always expand the smaller frontier first
        forward_first = len(frontier_f) <= len(frontier_b)

        # ---- FORWARD EXPANSION (outgoing links) ----
        cur_f = frontier_f if forward_first else frontier_f
        if cur_f:
            fmap = _expand_map(get_links, cur_f, max_workers)
            next_f: Set[str] = set()
            for u, nbrs in fmap.items():
                expansions += 1
                for v in _cap_set(nbrs, FORWARD_DEGREE_CAP):
                    if v in visited_f:
                        continue
                    par_f[v] = u
                    if v in visited_b:  # meet at v
                        left = _reconstruct_forward(par_f, v)
                        right = _reconstruct_backward(par_b_next, v)
                        return left + right
                    visited_f.add(v)
                    next_f.add(v)
                if len(next_f) >= FRONTIER_CAP or expansions > max_expansions:
                    break
            frontier_f = next_f

        if time.monotonic() - t0 > timeout - TIMEOUT_GRACE or expansions > max_expansions:
            return None

        # ---- BACKWARD EXPANSION (incoming links via backlinks) ----
        cur_b = frontier_b
        if cur_b:
            bmap = _expand_map(lambda n: get_backlinks(n, BACKLINK_DEGREE_CAP), cur_b, max_workers)
            next_b: Set[str] = set()
            for u, preds in bmap.items():
                expansions += 1
                for p in _cap_set(preds, BACKLINK_DEGREE_CAP):
                    if p in visited_b:
                        continue
                    # In reverse BFS, p -> u (p links to u). To reconstruct forward path,
                    # store "next toward d" from p as u.
                    par_b_next[p] = u
                    if p in visited_f:  # meet at p
                        left = _reconstruct_forward(par_f, p)
                        right = _reconstruct_backward(par_b_next, p)
                        return left + right
                    visited_b.add(p)
                    next_b.add(p)
                if len(next_b) >= FRONTIER_CAP or expansions > max_expansions:
                    break
            frontier_b = next_b

        if time.monotonic() - t0 > timeout or expansions > max_expansions:
            return None

    return None


def verify_path(path: List[str]) -> bool:
    """Check that every consecutive pair is a real article→article link."""
    if not path or len(path) == 1:
        return True
    for a, b in zip(path, path[1:]):
        if b not in get_links(a):
            return False
    return True
