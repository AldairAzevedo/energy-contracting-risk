"""Dados do enunciado (Tabelas 1 a 8) e montagem dos objetos de domínio."""

from typing import Dict, Mapping, Tuple

from src.core.contracts import (
    AuctionRule,
    AuctionType,
    Portfolio,
    Purchase,
    RemainingPosition,
    Strategy,
)
from src.core.pass_through import (
    DemandShareCap,
    FullPassThrough,
    PassThroughPolicy,
    ReferenceValueCap,
)
from src.core.settlement import MarketRules, SettlementEngine, YearMarket

YEARS: Tuple[int, ...] = (0, 1, 2, 3, 4, 5)
REFERENCE_VALUE = 100.0
COVERAGE_LIMIT = 1.05
HOURS_PER_YEAR = 8760
A3_DEMAND_SHARE = 0.02
INITIAL_DEMAND = 100.0
PAST_DEMAND: Mapping[int, float] = {-2: 99.0, -1: 97.0, 0: INITIAL_DEMAND}

REMAINING_CONTRACTS: Mapping[int, RemainingPosition] = {
    0: RemainingPosition(100.0, 102.0),
    1: RemainingPosition(80.0, 112.0),
    2: RemainingPosition(75.0, 98.0),
    3: RemainingPosition(45.0, 107.0),
    4: RemainingPosition(30.0, 89.0),
    5: RemainingPosition(15.0, 91.0),
}

AUCTION_RULES: Mapping[AuctionType, AuctionRule] = {
    AuctionType.A0: AuctionRule(lead_time=0, duration=2),
    AuctionType.A1: AuctionRule(lead_time=1, duration=4),
    AuctionType.A3: AuctionRule(lead_time=3, duration=15),
    AuctionType.A5: AuctionRule(lead_time=5, duration=30),
}

AUCTION_PRICES: Mapping[AuctionType, Tuple[float, ...]] = {
    AuctionType.A0: (113.0, 98.0, 103.0, 89.0, 104.0, 104.0),
    AuctionType.A1: (107.0, 99.0, 103.0, 105.0, 54.0),
    AuctionType.A3: (98.0, 103.0, 55.0),
    AuctionType.A5: (74.0,),
}

STRATEGY_VOLUMES: Mapping[str, Mapping[AuctionType, Tuple[float, ...]]] = {
    "Estratégia 1": {
        AuctionType.A0: (0.0, 6.0, 10.0, 3.0, 1.12, 0.0),
        AuctionType.A1: (20.0, 5.0, 30.0, 15.0, 15.0),
        AuctionType.A3: (2.0, 5.0, 9.0),
        AuctionType.A5: (18.0,),
    },
    "Estratégia 2": {
        AuctionType.A0: (1.0, 7.0, 12.0, 3.0, 15.0, 5.0),
        AuctionType.A1: (19.0, 5.0, 21.0, 10.0, 10.0),
        AuctionType.A3: (14.0, 4.0, 8.0),
        AuctionType.A5: (10.0,),
    },
    "Estratégia 3": {
        AuctionType.A0: (0.0, 6.0, 5.0, 3.0, 5.0, 5.0),
        AuctionType.A1: (16.0, 12.0, 21.0, 9.0, 10.0),
        AuctionType.A3: (25.0, 5.0, 6.0),
        AuctionType.A5: (13.0,),
    },
}

SCENARIO_DEMAND_AND_SPOT: Mapping[str, Tuple[Tuple[float, ...], Tuple[float, ...]]] = {
    "Cenário 1": (
        (100.00, 102.78, 105.64, 108.53, 111.67, 114.71),
        (135.00, 102.92, 97.70, 102.80, 103.68, 93.63),
    ),
    "Cenário 2": (
        (100.00, 101.53, 103.62, 105.65, 108.01, 110.67),
        (135.00, 128.81, 78.90, 114.39, 105.00, 100.63),
    ),
}


def build_strategy(name: str) -> Strategy:
    """Monta uma estratégia do enunciado com volumes (Tabelas 4 a 6) e preços (Tabela 3)."""
    purchases = tuple(
        Purchase(auction, year, volume, AUCTION_PRICES[auction][year])
        for auction, volumes in STRATEGY_VOLUMES[name].items()
        for year, volume in enumerate(volumes)
        if volume > 0.0
    )
    return Strategy(name, purchases)


def build_portfolios() -> Dict[str, Portfolio]:
    """Carteiras das três estratégias, incluindo os contratos remanescentes."""
    return {
        name: Portfolio(REMAINING_CONTRACTS, build_strategy(name), AUCTION_RULES)
        for name in STRATEGY_VOLUMES
    }


def build_engine() -> SettlementEngine:
    """Motor de contabilização com os parâmetros e limites de repasse do enunciado."""
    policy = PassThroughPolicy(
        {
            AuctionType.A0: ReferenceValueCap(REFERENCE_VALUE),
            AuctionType.A1: FullPassThrough(),
            AuctionType.A3: DemandShareCap(REFERENCE_VALUE, A3_DEMAND_SHARE, PAST_DEMAND),
            AuctionType.A5: FullPassThrough(),
        }
    )
    rules = MarketRules(REFERENCE_VALUE, COVERAGE_LIMIT, HOURS_PER_YEAR)
    return SettlementEngine(rules, policy)


def build_scenarios() -> Dict[str, Tuple[YearMarket, ...]]:
    """Cenários determinísticos 1 e 2 (Tabelas 7 e 8)."""
    return {
        name: tuple(
            YearMarket(year, demand, spot)
            for year, (demand, spot) in enumerate(zip(demands, spots))
        )
        for name, (demands, spots) in SCENARIO_DEMAND_AND_SPOT.items()
    }
