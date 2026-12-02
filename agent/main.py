"""Competition entry point for the Pokémon TCG agent."""

from __future__ import annotations

from pathlib import Path

from cg.api import Observation, to_observation_class

from policy import choose_action


DECK_PATH = Path(__file__).with_name("deck.csv")


def read_deck_csv() -> list[int]:
    """Return the 60 card IDs submitted as this agent's deck."""
    return [int(card_id) for card_id in DECK_PATH.read_text().splitlines() if card_id]


def agent(obs_dict: dict) -> list[int]:
    """Return a valid deck or action list for a competition observation."""
    obs: Observation = to_observation_class(obs_dict)
    if obs.select is None:
        return read_deck_csv()
    return choose_action(obs)
