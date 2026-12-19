"""Item 3: simulação de Monte Carlo de PLD e demanda."""

from collections import Counter
from dataclasses import dataclass, replace
from typing import Dict, Iterable, Mapping, Tuple

import numpy as np

from src.core.contracts import Portfolio
from src.core.risk import RiskSummary, summarize_risk
from src.core.settlement import SettlementEngine, YearMarket
from src.pipelines.deterministic import settle_path


@dataclass(frozen=True)
class SimulationConfig:
    """Parâmetros da simulação estocástica."""

    scenario_count: int = 100
    horizon: int = 5
    seed: int = 585
    spot_mean: float = 100.0
    spot_std: float = 33.0
    demand_growth: float = 1.028
    noise_limit: float = 1.5
    tail_probability: float = 0.05


@dataclass(frozen=True)
class SimulatedPaths:
    """Matrizes (cenário x ano) de PLD (R$/MWh) e demanda (MWm) para t = 1..T."""

    spot: np.ndarray
    demand: np.ndarray

    def scenario(self, index: int) -> Tuple[YearMarket, ...]:
        """Trajetória anual de um cenário."""
        return tuple(
            YearMarket(year, float(demand), float(spot))
            for year, (demand, spot) in enumerate(
                zip(self.demand[index], self.spot[index]), start=1
            )
        )


@dataclass(frozen=True)
class StrategyRisk:
    """Custos da distribuidora e pagamentos dos consumidores nos cenários simulados (R$)."""

    overcontracting: np.ndarray
    undercontracting: np.ndarray
    contractual: np.ndarray
    distributor_costs: np.ndarray
    consumer_payments: np.ndarray
    distributor_risk: RiskSummary
    consumer_risk: RiskSummary


def generate_paths(config: SimulationConfig, initial_demand: float) -> SimulatedPaths:
    """Sorteia os cenários; a demanda arredondada de cada ano alimenta o ano seguinte."""
    generator = np.random.default_rng(config.seed)
    shape = (config.scenario_count, config.horizon)
    spot = np.round(generator.normal(config.spot_mean, config.spot_std, shape), 2)
    noise = generator.uniform(-config.noise_limit, config.noise_limit, shape)
    demand = np.empty(shape)
    previous = np.full(config.scenario_count, initial_demand)
    for step in range(config.horizon):
        previous = np.round(config.demand_growth * previous + noise[:, step], 1)
        demand[:, step] = previous
    return SimulatedPaths(spot=spot, demand=demand)


def evaluate_strategy(
    portfolio: Portfolio, paths: SimulatedPaths, engine: SettlementEngine, tail_probability: float
) -> StrategyRisk:
    """Contabiliza uma carteira em todos os cenários e resume o risco."""
    settlements = [
        settle_path(portfolio, paths.scenario(index), engine) for index in range(len(paths.spot))
    ]
    costs = np.array([item.distributor_total for item in settlements])
    payments = np.array([item.consumer_total for item in settlements])
    return StrategyRisk(
        overcontracting=np.array([item.overcontracting_total for item in settlements]),
        undercontracting=np.array([item.undercontracting_total for item in settlements]),
        contractual=np.array([item.contractual_total for item in settlements]),
        distributor_costs=costs,
        consumer_payments=payments,
        distributor_risk=summarize_risk(costs, tail_probability),
        consumer_risk=summarize_risk(payments, tail_probability),
    )


def run_simulation(
    portfolios: Mapping[str, Portfolio],
    paths: SimulatedPaths,
    engine: SettlementEngine,
    tail_probability: float,
) -> Dict[str, StrategyRisk]:
    """Avalia todas as estratégias sobre os mesmos cenários."""
    return {
        name: evaluate_strategy(portfolio, paths, engine, tail_probability)
        for name, portfolio in portfolios.items()
    }


def count_best_by_seed(
    portfolios: Mapping[str, Portfolio],
    engine: SettlementEngine,
    config: SimulationConfig,
    initial_demand: float,
    seeds: Iterable[int],
) -> Dict[str, Counter]:
    """Conta, por critério, quantas vezes cada estratégia tem o menor valor ao trocar a semente."""
    counts: Dict[str, Counter] = {"expected": Counter(), "cvar": Counter(), "consumer": Counter()}
    for seed in seeds:
        paths = generate_paths(replace(config, seed=seed), initial_demand)
        results = run_simulation(portfolios, paths, engine, config.tail_probability)
        criteria = {
            "expected": {k: v.distributor_risk.expected for k, v in results.items()},
            "cvar": {k: v.distributor_risk.conditional_value_at_risk for k, v in results.items()},
            "consumer": {k: v.consumer_risk.expected for k, v in results.items()},
        }
        for criterion, values in criteria.items():
            counts[criterion][min(values, key=values.__getitem__)] += 1
    return counts
