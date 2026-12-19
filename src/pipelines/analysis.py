"""Execução integrada dos Itens 1, 2 e 3."""

from collections import Counter
from dataclasses import dataclass
from typing import Dict, Mapping, Sequence, Tuple

from src.core import case_data
from src.core.settlement import YearMarket
from src.pipelines.deterministic import MixResult, PeriodSettlement, compute_mix, run_scenarios
from src.pipelines.monte_carlo import (
    SimulatedPaths,
    SimulationConfig,
    StrategyRisk,
    count_best_by_seed,
    generate_paths,
    run_simulation,
)


@dataclass(frozen=True)
class AnalysisResults:
    """Resultados completos do trabalho."""

    mix: Mapping[str, MixResult]
    scenarios: Mapping[str, Sequence[YearMarket]]
    settlements: Mapping[str, Mapping[str, PeriodSettlement]]
    config: SimulationConfig
    paths: SimulatedPaths
    risk: Mapping[str, StrategyRisk]
    robustness: Mapping[str, Counter]
    robustness_seeds: int

    @property
    def strategies(self) -> Tuple[str, ...]:
        """Nomes das estratégias, na ordem do enunciado."""
        return tuple(self.mix)


def run_analysis(config: SimulationConfig, robustness_seeds: int = 200) -> AnalysisResults:
    """Calcula todos os resultados usados nas tabelas, gráficos e relatório."""
    portfolios = case_data.build_portfolios()
    engine = case_data.build_engine()
    scenarios: Dict[str, Tuple[YearMarket, ...]] = case_data.build_scenarios()
    paths = generate_paths(config, case_data.INITIAL_DEMAND)
    return AnalysisResults(
        mix=compute_mix(portfolios, case_data.YEARS),
        scenarios=scenarios,
        settlements=run_scenarios(portfolios, scenarios, engine),
        config=config,
        paths=paths,
        risk=run_simulation(portfolios, paths, engine, config.tail_probability),
        robustness=count_best_by_seed(
            portfolios, engine, config, case_data.INITIAL_DEMAND, range(robustness_seeds)
        ),
        robustness_seeds=robustness_seeds,
    )
