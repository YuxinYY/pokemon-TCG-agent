"""Protocol baseline. Uses legal random choices; this is not a trained policy."""

import random
from pathlib import Path


def read_deck() -> list[int]:
    path = Path(__file__).resolve().with_name("deck.csv")
    deck = [int(line.strip()) for line in path.read_text().splitlines() if line.strip()]
    if len(deck) != 60:
        raise ValueError("deck.csv must contain exactly 60 card IDs")
    return deck


def agent(obs_dict: dict) -> list[int]:
    selection = obs_dict.get("select")
    if selection is None:
        return read_deck()
    options = selection["option"]
    count = selection["maxCount"]
    minimum = selection["minCount"]
    if not 0 <= minimum <= count <= len(options):
        raise ValueError("Inconsistent selection bounds from simulator")
    return random.sample(range(len(options)), count)
