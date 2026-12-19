"""Medidas estatísticas e de risco sobre amostras equiprováveis de custos."""

import math
from dataclasses import dataclass

import numpy as np

_ROUNDING_GUARD = 1e-9


@dataclass(frozen=True)
class RiskSummary:
    """Estatísticas do custo não repassável (custos positivos são perdas)."""

    expected: float
    variance: float
    std_dev: float
    value_at_risk: float
    conditional_value_at_risk: float
    minimum: float
    maximum: float


def tail_size(sample_size: int, tail_probability: float) -> int:
    """Quantidade de cenários que compõem a cauda de maiores custos."""
    if not 0.0 < tail_probability < 1.0:
        raise ValueError("A probabilidade da cauda deve estar entre 0 e 1.")
    size = math.floor(sample_size * tail_probability + _ROUNDING_GUARD)
    if size < 1:
        raise ValueError("Amostra pequena demais para a probabilidade de cauda informada.")
    return size


def tail_mean(costs: np.ndarray, component: np.ndarray, tail: int) -> float:
    """Média de uma parcela do custo nos cenários de maior custo total."""
    return float(component[np.argsort(costs)[-tail:]].mean())


def summarize_risk(costs: np.ndarray, tail_probability: float) -> RiskSummary:
    """Resume a amostra: o VaR é o maior custo fora da cauda e o CVaR é a média da cauda."""
    ordered = np.sort(costs)
    tail = tail_size(ordered.size, tail_probability)
    return RiskSummary(
        expected=float(ordered.mean()),
        variance=float(ordered.var()),
        std_dev=float(ordered.std()),
        value_at_risk=float(ordered[-tail - 1]),
        conditional_value_at_risk=float(ordered[-tail:].mean()),
        minimum=float(ordered[0]),
        maximum=float(ordered[-1]),
    )
