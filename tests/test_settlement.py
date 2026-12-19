"""Testes da contabilização, incluindo o exemplo resolvido da disciplina."""

from typing import Tuple

import pytest

from src.core.case_data import AUCTION_RULES
from src.core.contracts import AuctionType, Portfolio, Purchase, RemainingPosition, Strategy
from src.core.pass_through import FullPassThrough, PassThroughPolicy, ReferenceValueCap
from src.core.settlement import (
    MarketRules,
    SettlementEngine,
    YearMarket,
    overcontracting_cost,
    undercontracting_cost,
)

_RULES = MarketRules(reference_value=100.0, coverage_limit=1.05, hours_per_year=8760)
_EXAMPLE_YEAR = 1


def _example_portfolio(with_optional_purchase: bool) -> Portfolio:
    purchases: Tuple[Purchase, ...] = (Purchase(AuctionType.A1, 0, 2.0, 120.0),)
    if with_optional_purchase:
        purchases += (Purchase(AuctionType.A0, _EXAMPLE_YEAR, 1.0, 89.0),)
    remaining = {_EXAMPLE_YEAR: RemainingPosition(8.0, 95.0)}
    return Portfolio(remaining, Strategy("exemplo", purchases), AUCTION_RULES)


def _example_engine() -> SettlementEngine:
    policy = PassThroughPolicy(
        {AuctionType.A0: ReferenceValueCap(100.0), AuctionType.A1: FullPassThrough()}
    )
    return SettlementEngine(MarketRules(100.0, 1.05, 1000), policy)


@pytest.mark.parametrize(
    ("with_a0", "demand", "spot", "loss", "payment"),
    [
        (False, 10.0, 70.0, 0.0, 1_000_000.0),
        (True, 10.0, 70.0, 14_500.0, 1_004_500.0),
        (False, 9.0, 60.0, 22_000.0, 918_000.0),
        (True, 9.0, 60.0, 60_450.0, 908_550.0),
        (False, 11.0, 200.0, 300_000.0, 1_100_000.0),
        (True, 11.0, 200.0, 0.0, 1_089_000.0),
        (False, 11.5, 200.0, 450_000.0, 1_150_000.0),
        (True, 11.5, 200.0, 150_000.0, 1_139_000.0),
    ],
)
def test_engine_reproduces_the_solved_example(
    with_a0: bool, demand: float, spot: float, loss: float, payment: float
) -> None:
    market = YearMarket(_EXAMPLE_YEAR, demand, spot)
    result = _example_engine().settle(_example_portfolio(with_a0), market)
    assert result.distributor_cost == pytest.approx(loss)
    assert result.consumer_payment == pytest.approx(payment)


@pytest.mark.parametrize("volume", [100.0, 102.0, 105.0])
def test_no_volume_cost_inside_the_coverage_band(volume: float) -> None:
    assert overcontracting_cost(volume, 100.0, 110.0, 60.0, _RULES) == pytest.approx(0.0)
    assert undercontracting_cost(volume, 100.0, 60.0, _RULES) == pytest.approx(0.0)


@pytest.mark.parametrize(("spot", "expected"), [(80.0, 20.0), (130.0, -30.0)])
def test_overcontracting_can_be_loss_or_gain(spot: float, expected: float) -> None:
    cost = overcontracting_cost(106.0, 100.0, 100.0, spot, _RULES)
    assert cost == pytest.approx(expected * 8760)


@pytest.mark.parametrize(("spot", "unit_cost"), [(80.0, 100.0), (100.0, 100.0), (130.0, 160.0)])
def test_undercontracting_is_always_a_loss(spot: float, unit_cost: float) -> None:
    cost = undercontracting_cost(98.0, 100.0, spot, _RULES)
    assert cost == pytest.approx(2.0 * unit_cost * 8760)
