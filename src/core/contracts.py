"""Contratos, leilões e carteira da distribuidora."""

from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Tuple


class AuctionType(Enum):
    """Leilões regulados disponíveis (Tabela 2)."""

    A0 = "A-0"
    A1 = "A-1"
    A3 = "A-3"
    A5 = "A-5"


@dataclass(frozen=True)
class AuctionRule:
    """Prazo até o início da entrega e duração do contrato, em anos."""

    lead_time: int
    duration: int


@dataclass(frozen=True)
class RemainingPosition:
    """Volume (MWm) e preço médio (R$/MWh) dos contratos remanescentes de um ano."""

    volume: float
    price: float


@dataclass(frozen=True)
class Purchase:
    """Compra realizada em um leilão."""

    auction: AuctionType
    auction_year: int
    volume: float
    price: float


@dataclass(frozen=True)
class Strategy:
    """Estratégia de contratação: nome e compras decididas."""

    name: str
    purchases: Tuple[Purchase, ...]


class Portfolio:
    """Carteira de contratos vigentes: remanescentes mais as compras de uma estratégia."""

    def __init__(
        self,
        remaining: Mapping[int, RemainingPosition],
        strategy: Strategy,
        rules: Mapping[AuctionType, AuctionRule],
    ) -> None:
        self._remaining = remaining
        self._rules = rules
        self.strategy = strategy

    def active_purchases(self, year: int) -> Tuple[Purchase, ...]:
        """Compras da estratégia que entregam energia no ano informado."""
        return tuple(item for item in self.strategy.purchases if self._delivers(item, year))

    def volume(self, year: int) -> float:
        """Volume contratado vigente no ano (MWm)."""
        new_volume = sum(item.volume for item in self.active_purchases(year))
        return self._remaining[year].volume + new_volume

    def mix_price(self, year: int) -> float:
        """Preço Mix do ano (R$/MWh): média dos contratos vigentes ponderada pelo volume."""
        remaining = self._remaining[year]
        new_cost = sum(item.volume * item.price for item in self.active_purchases(year))
        return (remaining.volume * remaining.price + new_cost) / self.volume(year)

    def _delivers(self, purchase: Purchase, year: int) -> bool:
        rule = self._rules[purchase.auction]
        start = purchase.auction_year + rule.lead_time
        return start <= year < start + rule.duration
