"""Feature extraction utilities for agent policies and experiments."""

from __future__ import annotations

from typing import Any


def extract_features(observation: Any) -> dict[str, Any]:
    """Return a small, serializable feature scaffold for an observation."""
    selection = observation.select
    return {
        "has_selection": selection is not None,
        "option_count": len(selection.option) if selection is not None else 0,
    }
