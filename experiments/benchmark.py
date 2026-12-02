"""Minimal benchmark entry point for local policy experiments."""

from __future__ import annotations

from time import perf_counter

from agent.policy import choose_action


def benchmark(observation: object, iterations: int = 1_000) -> float:
    """Return average policy-call time in seconds."""
    started_at = perf_counter()
    for _ in range(iterations):
        choose_action(observation)
    return (perf_counter() - started_at) / iterations
