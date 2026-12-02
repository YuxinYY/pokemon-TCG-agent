"""Search utilities for evaluating candidate game actions."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import TypeVar


T = TypeVar("T")


def best_candidate(candidates: Sequence[T], score: Callable[[T], float]) -> T | None:
    """Return the highest-scoring candidate, or ``None`` for no candidates."""
    return max(candidates, key=score, default=None)
