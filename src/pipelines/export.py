"""Persistência das tabelas de resultados em CSV."""

from pathlib import Path
from typing import List

from src.core.case_data import YEARS
from src.pipelines.analysis import AnalysisResults
from src.utils.csv_writer import write_table

_STRATEGY = "Estratégia"


def export_tables(results: AnalysisResults, directory: Path) -> List[Path]:
    """Grava as tabelas dos três itens e devolve os caminhos gerados."""
    return [
        _export_mix(results, directory),
        _export_settlements(results, directory),
        _export_paths(results, directory),
        _export_scenario_costs(results, directory),
        _export_risk(results, directory),
    ]


def _export_mix(results: AnalysisResults, directory: Path) -> Path:
    rows = [
        (name, year, mix.volumes[index], mix.prices[index])
        for name, mix in results.mix.items()
        for index, year in enumerate(YEARS)
    ]
    header = (_STRATEGY, "Ano", "Volume contratado (MWm)", "Preço Mix (R$/MWh)")
    return write_table(directory / "item1_preco_mix.csv", header, rows)


def _export_settlements(results: AnalysisResults, directory: Path) -> Path:
    rows = [
        (
            scenario,
            name,
            item.year,
            item.consumer_payment,
            item.overcontracting,
            item.undercontracting,
            item.contractual,
            item.distributor_cost,
        )
        for scenario, by_strategy in results.settlements.items()
        for name, period in by_strategy.items()
        for item in period.years
    ]
    header = (
        "Cenário",
        _STRATEGY,
        "Ano",
        "Pagamento dos consumidores (R$)",
        "Sobrecontratação (R$)",
        "Subcontratação (R$)",
        "Não repasse contratual (R$)",
        "Custo não repassável (R$)",
    )
    return write_table(directory / "item2_cenarios.csv", header, rows)


def _export_paths(results: AnalysisResults, directory: Path) -> Path:
    years = range(1, results.config.horizon + 1)
    header = ["Cenário"]
    header += [f"PLD ano {year} (R$/MWh)" for year in years]
    header += [f"Demanda ano {year} (MWm)" for year in years]
    rows = [
        [index, *map(float, spot), *map(float, demand)]
        for index, (spot, demand) in enumerate(
            zip(results.paths.spot, results.paths.demand), start=1
        )
    ]
    return write_table(directory / "item3_cenarios_sorteados.csv", header, rows)


def _export_scenario_costs(results: AnalysisResults, directory: Path) -> Path:
    header = ["Cenário"]
    header += [f"Custo não repassável {name} (R$)" for name in results.strategies]
    header += [f"Pagamento dos consumidores {name} (R$)" for name in results.strategies]
    columns = [risk.distributor_costs for risk in results.risk.values()]
    columns += [risk.consumer_payments for risk in results.risk.values()]
    rows = [[index, *map(float, values)] for index, values in enumerate(zip(*columns), start=1)]
    return write_table(directory / "item3_custos_por_cenario.csv", header, rows)


def _export_risk(results: AnalysisResults, directory: Path) -> Path:
    header = (
        _STRATEGY,
        "Valor esperado (R$)",
        "Variância (R$²)",
        "Desvio padrão (R$)",
        "VaR 5% (R$)",
        "CVaR 5% (R$)",
        "Mínimo (R$)",
        "Máximo (R$)",
        "Pagamento esperado dos consumidores (R$)",
    )
    rows = [
        (
            name,
            risk.distributor_risk.expected,
            risk.distributor_risk.variance,
            risk.distributor_risk.std_dev,
            risk.distributor_risk.value_at_risk,
            risk.distributor_risk.conditional_value_at_risk,
            risk.distributor_risk.minimum,
            risk.distributor_risk.maximum,
            risk.consumer_risk.expected,
        )
        for name, risk in results.risk.items()
    ]
    return write_table(directory / "item3_estatisticas_risco.csv", header, rows)
