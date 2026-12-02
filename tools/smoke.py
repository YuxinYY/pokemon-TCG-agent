"""Exercise the project or random policy in the official local native SDK."""

import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sdk"))
sys.path.insert(0, str(ROOT / "agent"))

from main import agent as project_agent, read_deck_csv  # noqa: E402
from random_policy import agent as random_agent  # noqa: E402
from cg.game import battle_finish, battle_select, battle_start  # noqa: E402


def run(games: int, max_steps: int, seed: int, policy: str = "project") -> list[dict]:
    random.seed(seed)
    agent = project_agent if policy == "project" else random_agent
    deck = read_deck_csv()
    assert agent({"select": None, "current": None, "logs": [], "search_begin_input": None}) == deck
    results = []
    for game in range(games):
        started = time.perf_counter()
        obs, start = battle_start(deck, deck, reverse_player=bool(game % 2))
        if obs is None:
            raise RuntimeError(f"Deck rejected: player={start.errorPlayer}, type={start.errorType}")
        try:
            for step in range(max_steps + 1):
                if obs["current"]["result"] >= 0:
                    break
                if step == max_steps:
                    raise RuntimeError(f"Game exceeded {max_steps} steps")
                selection = obs["select"]
                action = agent(obs)
                assert selection["minCount"] <= len(action) <= selection["maxCount"]
                assert len(set(action)) == len(action)
                assert all(type(i) is int and 0 <= i < len(selection["option"]) for i in action)
                obs = battle_select(action)
            result = {
                "game": game + 1,
                "result": obs["current"]["result"],
                "decisions": step,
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
    parser.add_argument("--policy", choices=("project", "random"), default="project")
    args = parser.parse_args()
    if args.games < 1 or args.max_steps < 1:
        parser.error("games and max-steps must be positive")
    results = run(args.games, args.max_steps, args.seed, args.policy)
    output = ROOT / f"runs/smoke-{args.policy}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"policy": args.policy, "python_seed": args.seed, "results": results}, indent=2) + "\n")
