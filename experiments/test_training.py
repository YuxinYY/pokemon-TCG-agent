"""Checks for the trainable action policy."""

from dataclasses import dataclass

from linear_policy import probabilities, update


@dataclass
class Option:
    type: int


@dataclass
class Selection:
    context: int
    option: list[Option]


def test_win_increases_probability_of_selected_action() -> None:
    selection = Selection(0, [Option(8), Option(14)])
    weights = {}
    before = probabilities(selection, weights)
    update(weights, [(selection, 0, before)], 1.0, 0.5)
    assert probabilities(selection, weights)[0] > before[0]


def test_loss_decreases_probability_of_selected_action() -> None:
    selection = Selection(0, [Option(8), Option(14)])
    weights = {}
    before = probabilities(selection, weights)
    update(weights, [(selection, 0, before)], -1.0, 0.5)
    assert probabilities(selection, weights)[0] < before[0]
