"""Configuração global e fixtures reutilizáveis para os testes automatizados."""

import pytest

from src.pipelines.analysis import AnalysisResults, run_analysis
from src.pipelines.monte_carlo import SimulationConfig


@pytest.fixture(scope="session")
def official_results() -> AnalysisResults:
    """Resultados com os parâmetros do enunciado, sem a repetição de sementes."""
    return run_analysis(SimulationConfig(), robustness_seeds=0)
