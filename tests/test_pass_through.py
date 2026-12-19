"""Testes dos limites de repasse contratual (Tabela 2)."""

import pytest

from src.core.contracts import AuctionType, Purchase
from src.core.pass_through import DemandShareCap, FullPassThrough, ReferenceValueCap

_PAST_DEMAND = {-2: 99.0, -1: 97.0, 0: 100.0}


@pytest.mark.parametrize(("price", "expected"), [(104.0, 20.0), (100.0, 0.0), (89.0, 0.0)])
def test_a0_is_capped_at_reference_value(price: float, expected: float) -> None:
    purchase = Purchase(AuctionType.A0, 4, 5.0, price)
    assert ReferenceValueCap(100.0).blocked_cost_rate(purchase) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("auction_year", "volume", "price", "expected"),
    [
        (1, 5.0, 103.0, (5.0 - 0.02 * 97.0) * 3.0),
        (1, 1.94, 103.0, 0.0),
        (0, 25.0, 98.0, 0.0),
        (2, 5.0, 110.0, (5.0 - 2.0) * 10.0),
    ],
)
def test_a3_cap_applies_only_above_two_percent_of_lagged_demand(
    auction_year: int, volume: float, price: float, expected: float
) -> None:
    rule = DemandShareCap(100.0, 0.02, _PAST_DEMAND)
    purchase = Purchase(AuctionType.A3, auction_year, volume, price)
    assert rule.blocked_cost_rate(purchase) == pytest.approx(expected)


def test_full_pass_through_never_blocks_cost() -> None:
    assert FullPassThrough().blocked_cost_rate(Purchase(AuctionType.A1, 0, 20.0, 150.0)) == 0.0
