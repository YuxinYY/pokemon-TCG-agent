"""Exercise the agent in the exact native SDK shipped with competition data."""

import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data/raw/sample_submission/sample_submission/sample_submission"
sys.path.insert(0, str(SAMPLE))
sys.path.insert(0, str(ROOT / "agent"))

from main import agent, read_deck  # noqa: E402
from cg.game import battle_finish, battle_select, battle_start  # noqa: E402


def run(games: int, max_steps: int, seed: int) -> list[dict]:
    random.seed(seed)
    deck = read_deck()
    assert agent({"select": None}) == deck
    results = []
    for game in range(games):
        started = time.perf_counter()
        obs, start = battle_start(deck, deck, reverse_player=bool(game % 2))
        if obs is None:
            raise RuntimeError(f"Deck rejected: player={start.errorPlayer}, type={start.errorType}")
        try:
            for step in range(1, max_steps + 1):
                if obs["current"]["result"] >= 0:
                    break
                selection = obs["select"]
                action = agent(obs)
                assert selection["minCount"] <= len(action) <= selection["maxCount"]
                assert len(set(action)) == len(action)
                assert all(type(i) is int and 0 <= i < len(selection["option"]) for i in action)
                obs = battle_select(action)
            else:
                raise RuntimeError(f"Game exceeded {max_steps} steps")
            result = {
                "game": game + 1,
                "result": obs["current"]["result"],
                "decisions": step - 1,
                "seconds": round(time.perf_counter() - started, 3),
                "turn": obs["current"]["turn"],
                "end_reason": next((log.get("reason") for log in reversed(obs["logs"]) if log.get("type") == 23), None),
            }
            results.append(result)
            print(json.dumps(result), flush=True)
        finally:
            battle_finish()
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=3)
    parser.add_argument("--max-steps", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=42, help="Seeds Python choices; native shuffling may differ")
    args = parser.parse_args()
    if args.games < 1 or args.max_steps < 1:
        parser.error("games and max-steps must be positive")
    results = run(args.games, args.max_steps, args.seed)
    output = ROOT / "runs/smoke.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"python_seed": args.seed, "results": results}, indent=2) + "\n")
