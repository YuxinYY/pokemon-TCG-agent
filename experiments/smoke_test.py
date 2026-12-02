"""Run a bounded self-play battle with the local competition simulator."""

from cg.game import battle_finish, battle_select, battle_start
from main import agent, read_deck_csv


def main() -> None:
    deck = read_deck_csv()
    observation, result = battle_start(deck, deck)
    if observation is None:
        raise RuntimeError(
            f"Battle initialization failed: player={result.errorPlayer}, "
            f"error={result.errorType}"
        )
    try:
        for step in range(1, 1001):
            if observation.get("select") is None or not observation["select"]["option"]:
                print(f"Battle ended after {step - 1} selections.")
                break
            action = agent(observation)
            try:
                observation = battle_select(action)
            except (IndexError, ValueError) as error:
                raise RuntimeError(
                    f"Simulator rejected action {action} at selection {step}; "
                    f"selection={observation['select']}"
                ) from error
        else:
            print("Reached the 1,000-selection limit; battle may still be ongoing.")
    finally:
        battle_finish()


if __name__ == "__main__":
    main()
