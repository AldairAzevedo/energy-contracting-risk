"""Contabilização anual da distribuidora: custos repassáveis e não repassáveis."""

from dataclasses import dataclass

from src.core.contracts import Portfolio
from src.core.pass_through import PassThroughPolicy


@dataclass(frozen=True)
class MarketRules:
    """Parâmetros da contabilização anual."""

    reference_value: float
    coverage_limit: float
    hours_per_year: int


@dataclass(frozen=True)
class YearMarket:
    """Demanda (MWm) e PLD (R$/MWh) realizados em um ano."""

    year: int
    demand: float
    spot_price: float


@dataclass(frozen=True)
class YearSettlement:
    """Resultado financeiro de um ano, em R$."""

    year: int
    volume: float
    mix_price: float
    overcontracting: float
    undercontracting: float
    contractual: float
    consumer_payment: float

    @property
    def distributor_cost(self) -> float:
        """Total não repassável absorvido pela distribuidora (negativo indica ganho)."""
        return self.overcontracting + self.undercontracting + self.contractual


def overcontracting_cost(
    volume: float, demand: float, mix_price: float, spot_price: float, rules: MarketRules
) -> float:
    """Resultado do volume acima do limite de cobertura: compra ao Mix e venda ao PLD (R$)."""
    excess = max(0.0, volume - rules.coverage_limit * demand)
    return excess * (mix_price - spot_price) * rules.hours_per_year


def undercontracting_cost(
    volume: float, demand: float, spot_price: float, rules: MarketRules
) -> float:
    """Compra da falta não repassada ao consumidor, somada à penalidade (R$)."""
    shortage = max(0.0, demand - volume)
    unrecovered = spot_price - min(spot_price, rules.reference_value)
    penalty = max(spot_price, rules.reference_value)
    return shortage * (unrecovered + penalty) * rules.hours_per_year


class SettlementEngine:
    """Contabiliza uma carteira diante da demanda e do PLD de cada ano."""

    def __init__(self, rules: MarketRules, policy: PassThroughPolicy) -> None:
        self._rules = rules
        self._policy = policy

    def settle(self, portfolio: Portfolio, market: YearMarket) -> YearSettlement:
        """Apura os custos do ano e os divide entre distribuidora e consumidores."""
        volume = portfolio.volume(market.year)
        mix_price = portfolio.mix_price(market.year)
        over = overcontracting_cost(
            volume, market.demand, mix_price, market.spot_price, self._rules
        )
        under = undercontracting_cost(volume, market.demand, market.spot_price, self._rules)
        contractual = self._rules.hours_per_year * self._policy.blocked_cost_rate(
            portfolio.active_purchases(market.year)
        )
        total = self._total_cost(volume, mix_price, market)
        return YearSettlement(
            year=market.year,
            volume=volume,
            mix_price=mix_price,
            overcontracting=over,
            undercontracting=under,
            contractual=contractual,
            consumer_payment=total - over - under - contractual,
        )

    def _total_cost(self, volume: float, mix_price: float, market: YearMarket) -> float:
        """Contratos, saldo no curto prazo e penalidade por falta (R$)."""
        shortage = max(0.0, market.demand - volume)
        penalty = shortage * max(market.spot_price, self._rules.reference_value)
        contracts = volume * mix_price
        spot_balance = (market.demand - volume) * market.spot_price
        return (contracts + spot_balance + penalty) * self._rules.hours_per_year
