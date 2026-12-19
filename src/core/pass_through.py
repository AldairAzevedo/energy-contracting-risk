"""Limites de repasse contratual específicos de cada leilão (Tabela 2)."""

from abc import ABC, abstractmethod
from typing import Mapping

from src.core.contracts import AuctionType, Purchase


class PassThroughRule(ABC):
    """Regra que define a parcela do preço de um contrato que não chega ao consumidor."""

    @abstractmethod
    def blocked_cost_rate(self, purchase: Purchase) -> float:
        """Custo não repassável por hora de entrega (R$/h)."""


class FullPassThrough(PassThroughRule):
    """Repasse total (A-1 e A-5)."""

    def blocked_cost_rate(self, purchase: Purchase) -> float:
        return 0.0


class ReferenceValueCap(PassThroughRule):
    """Repasse limitado ao VR para todo o volume (A-0)."""

    def __init__(self, reference_value: float) -> None:
        self._reference_value = reference_value

    def blocked_cost_rate(self, purchase: Purchase) -> float:
        return purchase.volume * max(0.0, purchase.price - self._reference_value)


class DemandShareCap(PassThroughRule):
    """Repasse total até uma fração da demanda de dois anos antes; acima dela, até o VR (A-3)."""

    _DEMAND_LAG = 2

    def __init__(
        self, reference_value: float, demand_share: float, past_demand: Mapping[int, float]
    ) -> None:
        self._reference_value = reference_value
        self._demand_share = demand_share
        self._past_demand = past_demand

    def blocked_cost_rate(self, purchase: Purchase) -> float:
        free_volume = (
            self._demand_share * self._past_demand[purchase.auction_year - self._DEMAND_LAG]
        )
        capped_volume = max(0.0, purchase.volume - free_volume)
        return capped_volume * max(0.0, purchase.price - self._reference_value)


class PassThroughPolicy:
    """Soma as parcelas não repassáveis dos contratos vigentes, conforme a regra de cada leilão."""

    def __init__(self, rules: Mapping[AuctionType, PassThroughRule]) -> None:
        self._rules = rules

    def blocked_cost_rate(self, purchases: tuple[Purchase, ...]) -> float:
        """Custo não repassável por hora (R$/h) do conjunto de contratos."""
        return sum(self._rules[item.auction].blocked_cost_rate(item) for item in purchases)
