"""Testes dos volumes vigentes e do Preço Mix."""

import pytest

from src.core.case_data import AUCTION_RULES, YEARS, build_portfolios
from src.core.contracts import AuctionType, Portfolio, Purchase, RemainingPosition, Strategy

_E1 = "Estratégia 1"


@pytest.mark.parametrize(
    ("auction", "expected_years"),
    [
        (AuctionType.A0, {0, 1}),
        (AuctionType.A1, {1, 2, 3, 4}),
        (AuctionType.A3, {3, 4, 5}),
        (AuctionType.A5, {5}),
    ],
)
def test_delivery_window_follows_lead_time_and_duration(
    auction: AuctionType, expected_years: set[int]
) -> None:
    strategy = Strategy("teste", (Purchase(auction, 0, 1.0, 100.0),))
    portfolio = Portfolio({}, strategy, AUCTION_RULES)
    assert {year for year in YEARS if portfolio.active_purchases(year)} == expected_years


@pytest.mark.parametrize(
    ("name", "volumes"),
    [
        (_E1, [100, 106, 116, 115, 111.12, 115.12]),
        ("Estratégia 2", [101, 107, 118, 119, 121, 117]),
        ("Estratégia 3", [100, 102, 114, 127, 126, 126]),
    ],
)
def test_contracted_volumes(name: str, volumes: list[float]) -> None:
    portfolio = build_portfolios()[name]
    assert [portfolio.volume(year) for year in YEARS] == pytest.approx(volumes)


def test_mix_price_matches_hand_calculation() -> None:
    portfolio = build_portfolios()[_E1]
    expected = (80 * 112 + 6 * 98 + 20 * 107) / 106
    assert portfolio.mix_price(1) == pytest.approx(expected)


def test_mix_price_in_last_year_matches_hand_calculation() -> None:
    portfolio = build_portfolios()[_E1]
    cost = 15 * 91 + 1.12 * 104 + 30 * 103 + 15 * 105 + 15 * 54
    cost += 2 * 98 + 5 * 103 + 9 * 55 + 18 * 74 + 5 * 99
    assert portfolio.mix_price(5) == pytest.approx(cost / 115.12)


def test_mix_without_purchases_is_the_remaining_price() -> None:
    portfolio = Portfolio({0: RemainingPosition(10.0, 95.0)}, Strategy("vazia", ()), AUCTION_RULES)
    assert portfolio.mix_price(0) == pytest.approx(95.0)
