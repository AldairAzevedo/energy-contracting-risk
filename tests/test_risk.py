"""Testes das medidas de risco."""

import numpy as np
import pytest

from src.core.risk import summarize_risk, tail_size


@pytest.mark.parametrize(
    ("losses", "expected", "value_at_risk", "conditional"),
    [
        ([0.0] * 32 + [22.0] * 6 + [300.0, 450.0], 22.05, 22.0, 375.0),
        ([14.5] * 32 + [60.45] * 6 + [0.0, 150.0], 24.4175, 60.45, 105.225),
    ],
)
def test_risk_measures_reproduce_the_solved_example(
    losses: list[float], expected: float, value_at_risk: float, conditional: float
) -> None:
    summary = summarize_risk(np.array(losses), 0.05)
    assert summary.expected == pytest.approx(expected)
    assert summary.value_at_risk == pytest.approx(value_at_risk)
    assert summary.conditional_value_at_risk == pytest.approx(conditional)


def test_one_hundred_scenarios_use_position_95_and_the_five_largest() -> None:
    summary = summarize_risk(np.arange(100, 0, -1, dtype=float), 0.05)
    assert summary.value_at_risk == pytest.approx(95.0)
    assert summary.conditional_value_at_risk == pytest.approx(98.0)
    assert summary.variance == pytest.approx(833.25)


@pytest.mark.parametrize(("size", "probability"), [(100, 0.0), (100, 1.0), (10, 0.05)])
def test_invalid_tail_is_rejected(size: int, probability: float) -> None:
    with pytest.raises(ValueError):
        tail_size(size, probability)
