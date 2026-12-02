"""Smoke tests for the baseline agent components."""

from agent.policy import choose_action


class _Selection:
    minCount = 1
    maxCount = 2
    option = ["first", "second"]


class _Observation:
    select = _Selection()


def test_baseline_selects_minimum_legal_actions() -> None:
    assert choose_action(_Observation()) == [0]
