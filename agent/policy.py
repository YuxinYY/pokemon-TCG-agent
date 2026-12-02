"""Local LLM-assisted policy with a deterministic legal-action fallback."""

from __future__ import annotations

import dataclasses
import json
import os
import urllib.request
from typing import Any
from functools import lru_cache

from linear_policy import load_weights, probabilities


@lru_cache(maxsize=1)
def _weights(path: str) -> dict[str, float]:
    return load_weights(path)


def _fallback(selection: Any) -> list[int]:
    options = selection.option
    if selection.minCount == 1 and selection.maxCount == 1:
        priorities = {13: 0, 9: 1, 8: 2, 7: 3, 10: 4, 14: 5}
        return [min(range(len(options)), key=lambda i: priorities.get(int(options[i].type), 6))]
    return list(range(selection.minCount))


def choose_action(observation: Any) -> list[int]:
    """Select indices, optionally asking a local Ollama model for a choice."""
    selection = observation.select
    if not selection.option:
        return []
    fallback = _fallback(selection)
    checkpoint = os.environ.get("PTCG_CHECKPOINT")
    if checkpoint and selection.minCount == selection.maxCount == 1:
        probs = probabilities(selection, _weights(checkpoint))
        return [max(range(len(probs)), key=probs.__getitem__)]
    if os.environ.get("PTCG_USE_LLM") != "1":
        return fallback
    prompt = (
        "You are playing Pokemon TCG. Choose legal option indices for the current "
        "selection. Return only JSON: {\"indices\":[0]}. Respect minCount and "
        "maxCount, use distinct indices, and prefer actions that advance the game. "
        "Options are indexed in their given order. Observation: "
        + json.dumps(dataclasses.asdict(observation), default=int, separators=(",", ":"))
    )
    request = urllib.request.Request(
        os.environ.get("PTCG_OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat",
        data=json.dumps({"model": os.environ.get("PTCG_MODEL", "qwen3:0.6b"),
                         "messages": [{"role": "user", "content": prompt}],
                         "stream": False, "think": False, "format": "json",
                         "options": {"temperature": 0, "num_predict": 80}}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            content = json.loads(response.read())["message"]["content"]
        indices = json.loads(content)["indices"]
        if (isinstance(indices, list) and selection.minCount <= len(indices) <= selection.maxCount
                and all(type(i) is int and 0 <= i < len(selection.option) for i in indices)
                and len(set(indices)) == len(indices)):
            return indices
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return fallback
