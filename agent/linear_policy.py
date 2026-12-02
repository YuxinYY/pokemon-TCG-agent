"""Small contextual action-ranking policy shared by training and inference."""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any


def features(selection: Any, option: Any) -> tuple[str, str]:
    return (f"type:{int(option.type)}", f"context:{int(selection.context)}:type:{int(option.type)}")


def probabilities(selection: Any, weights: dict[str, float]) -> list[float]:
    scores = [sum(weights.get(key, 0.0) for key in features(selection, option))
              for option in selection.option]
    maximum = max(scores)
    values = [math.exp(max(-50.0, score - maximum)) for score in scores]
    total = sum(values)
    return [value / total for value in values]


def sample_action(selection: Any, weights: dict[str, float], rng: random.Random) -> tuple[int, list[float]]:
    probs = probabilities(selection, weights)
    return rng.choices(range(len(probs)), weights=probs, k=1)[0], probs


def update(weights: dict[str, float], trajectory: list[tuple[Any, int, list[float]]],
           reward: float, learning_rate: float) -> None:
    """Apply a normalized REINFORCE update using the terminal game reward."""
    if not trajectory:
        return
    scale = learning_rate * reward / len(trajectory)
    for selection, chosen, probs in trajectory:
        for index, option in enumerate(selection.option):
            delta = scale * ((1.0 if index == chosen else 0.0) - probs[index])
            for key in features(selection, option):
                weights[key] = weights.get(key, 0.0) + delta


def load_weights(path: str | Path) -> dict[str, float]:
    data = json.loads(Path(path).read_text())
    if data.get("format") != "ptcg-linear-policy-v1" or not isinstance(data.get("weights"), dict):
        raise ValueError("Unsupported policy checkpoint")
    return {str(key): float(value) for key, value in data["weights"].items()}
