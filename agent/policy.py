"""Decision policy hooks for the competition agent."""

from __future__ import annotations

from typing import Any


def choose_action(observation: Any) -> list[int]:
    """Select a valid action.

    This conservative baseline takes the first legal choices. Replace it with
    model- or heuristic-driven logic as the agent develops.
    """
    selection = observation.select
    return list(range(selection.minCount))
