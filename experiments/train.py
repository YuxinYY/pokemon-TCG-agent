"""Train and evaluate a small action policy against the baseline."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from cg.api import to_observation_class
from cg.game import battle_finish, battle_select, battle_start
from cg.sim import Battle, lib
from linear_policy import load_weights, probabilities, sample_action, update
from main import read_deck_csv
from policy import _fallback


def run_game(weights: dict[str, float], learner: int, rng: random.Random,
             max_steps: int, training: bool) -> tuple[int | None, int, list]:
    deck = read_deck_csv()
    raw, start = battle_start(deck, deck)
    if raw is None:
        raise RuntimeError(f"Battle start failed: player={start.errorPlayer}, error={start.errorType}")
    trajectory = []
    try:
        for step in range(max_steps + 1):
            result = raw["current"]["result"]
            if result in (0, 1, 2):
                return result, step, trajectory
            if step == max_steps:
                break
            observation = to_observation_class(raw)
            selection = observation.select
            if selection is None or not selection.option:
                raise RuntimeError("Simulator returned no choices before a final result")
            player = lib.GetBattleData(Battle.battle_ptr).selectPlayer
            if player not in (0, 1):
                raise RuntimeError(f"Invalid selecting player: {player}")
            if player == learner and selection.minCount == selection.maxCount == 1:
                if training:
                    index, probs = sample_action(selection, weights, rng)
                    trajectory.append((selection, index, probs))
                else:
                    probs = probabilities(selection, weights)
                    index = max(range(len(probs)), key=probs.__getitem__)
                action = [index]
            else:
                action = _fallback(selection)
            raw = battle_select(action)
        return None, max_steps, trajectory
    finally:
        battle_finish()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--games", type=int, default=100)
    parser.add_argument("--eval-games", type=int, default=20)
    parser.add_argument("--max-steps", type=int, default=1000)
    parser.add_argument("--learning-rate", type=float, default=0.5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--checkpoint", type=Path, default=Path("models/policy.json"))
    parser.add_argument("--resume", action="store_true", help="Load weights from checkpoint")
    args = parser.parse_args()
    if args.games < 0 or args.eval_games < 0 or args.max_steps <= 0 or args.learning_rate <= 0:
        parser.error("games must be nonnegative; max-steps and learning-rate must be positive")
    rng = random.Random(args.seed)
    weights = load_weights(args.checkpoint) if args.resume else {}
    counts = {"wins": 0, "losses": 0, "draws": 0, "truncated": 0}
    for game in range(args.games):
        learner = game % 2
        result, _, trajectory = run_game(weights, learner, rng, args.max_steps, True)
        if result is None:
            counts["truncated"] += 1
            continue
        reward = 0.0 if result == 2 else (1.0 if result == learner else -1.0)
        counts["draws" if result == 2 else "wins" if reward > 0 else "losses"] += 1
        update(weights, trajectory, reward, args.learning_rate)
    args.checkpoint.parent.mkdir(parents=True, exist_ok=True)
    args.checkpoint.write_text(json.dumps({"format": "ptcg-linear-policy-v1", "weights": weights,
                                          "games": args.games, "seed": args.seed}, indent=2) + "\n")
    print(f"Training: {counts}; checkpoint: {args.checkpoint}; weights: {len(weights)}")
    counts = {"wins": 0, "losses": 0, "draws": 0, "truncated": 0}
    for game in range(args.eval_games):
        learner = game % 2
        result, _, _ = run_game(weights, learner, rng, args.max_steps, False)
        key = "truncated" if result is None else "draws" if result == 2 else "wins" if result == learner else "losses"
        counts[key] += 1
    print(f"Evaluation against baseline: {counts}")


if __name__ == "__main__":
    main()
