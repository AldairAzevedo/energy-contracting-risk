"""Itens 1 e 2: Preço Mix e contabilização nos cenários determinísticos."""

from dataclasses import dataclass
from typing import Dict, Mapping, Sequence, Tuple

from src.core.contracts import Portfolio
from src.core.settlement import SettlementEngine, YearMarket, YearSettlement


@dataclass(frozen=True)
class MixResult:
    """Volumes (MWm) e Preço Mix (R$/MWh) por ano de uma estratégia."""

    volumes: Tuple[float, ...]
    prices: Tuple[float, ...]

    @property
    def simple_average(self) -> float:
        """Média aritmética dos preços anuais."""
        return sum(self.prices) / len(self.prices)

    @property
    def weighted_average(self) -> float:
        """Média dos preços anuais ponderada pelo volume contratado."""
        cost = sum(volume * price for volume, price in zip(self.volumes, self.prices))
        return cost / sum(self.volumes)


@dataclass(frozen=True)
class PeriodSettlement:
    """Contabilização de uma estratégia ao longo de vários anos."""

    years: Tuple[YearSettlement, ...]

    @property
    def consumer_total(self) -> float:
        """Pagamento dos consumidores no período (R$)."""
        return sum(item.consumer_payment for item in self.years)

    @property
    def distributor_total(self) -> float:
        """Custo não repassável no período (R$)."""
        return sum(item.distributor_cost for item in self.years)

    @property
    def overcontracting_total(self) -> float:
        """Resultado da sobrecontratação no período (R$)."""
        return sum(item.overcontracting for item in self.years)

    @property
    def undercontracting_total(self) -> float:
        """Custo da subcontratação no período (R$)."""
        return sum(item.undercontracting for item in self.years)

    @property
    def contractual_total(self) -> float:
        """Custo de não repasse contratual no período (R$)."""
        return sum(item.contractual for item in self.years)


def compute_mix(portfolios: Mapping[str, Portfolio], years: Sequence[int]) -> Dict[str, MixResult]:
    """Item 1: volumes vigentes e Preço Mix anual de cada estratégia."""
    return {
        name: MixResult(
            volumes=tuple(portfolio.volume(year) for year in years),
            prices=tuple(portfolio.mix_price(year) for year in years),
        )
        for name, portfolio in portfolios.items()
    }


def settle_path(
    portfolio: Portfolio, markets: Sequence[YearMarket], engine: SettlementEngine
) -> PeriodSettlement:
    """Contabiliza uma carteira em uma trajetória de demanda e PLD."""
    return PeriodSettlement(tuple(engine.settle(portfolio, market) for market in markets))


def run_scenarios(
    portfolios: Mapping[str, Portfolio],
    scenarios: Mapping[str, Sequence[YearMarket]],
    engine: SettlementEngine,
) -> Dict[str, Dict[str, PeriodSettlement]]:
    """Item 2: contabiliza todas as estratégias em todos os cenários."""
    return {
        scenario: {
            name: settle_path(portfolio, markets, engine) for name, portfolio in portfolios.items()
        }
        for scenario, markets in scenarios.items()
    }
