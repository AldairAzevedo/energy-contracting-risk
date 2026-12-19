"""Testes de integração: resultados, conclusões do relatório e arquivos gerados."""

from pathlib import Path

import pytest
from docx import Document

from src.pipelines.analysis import AnalysisResults, run_analysis
from src.pipelines.export import export_tables
from src.pipelines.monte_carlo import SimulationConfig
from src.ui.charts import generate_charts
from src.ui.docx_builder import keep_units_together
from src.ui.report import build_report

_E1, _E2, _E3 = "Estratégia 1", "Estratégia 2", "Estratégia 3"
_CREST = Path(__file__).resolve().parent.parent / "report" / "assets" / "brasao_ufam.jpg"


@pytest.fixture(scope="module", name="results")
def fixture_results() -> AnalysisResults:
    return run_analysis(SimulationConfig(), robustness_seeds=3)


def test_mix_ranking_supports_the_report(results: AnalysisResults) -> None:
    by_simple = sorted(results.mix, key=lambda name: results.mix[name].simple_average)
    by_weight = sorted(results.mix, key=lambda name: results.mix[name].weighted_average)
    assert by_simple == by_weight == [_E1, _E3, _E2]


def test_scenario_rankings_support_the_report(results: AnalysisResults) -> None:
    for periods in results.settlements.values():
        assert min(periods, key=lambda name: periods[name].consumer_total) == _E1
        assert min(periods, key=lambda name: periods[name].distributor_total) == _E3
        assert max(periods, key=lambda name: periods[name].distributor_total) == _E2


def test_year_four_shortage_matches_hand_calculation(results: AnalysisResults) -> None:
    year = results.settlements["Cenário 1"][_E1].years[4]
    assert year.undercontracting == pytest.approx((111.67 - 111.12) * (3.68 + 103.68) * 8760)
    assert year.contractual == pytest.approx((1.12 * 4 + (5 - 1.94) * 3) * 8760)


def test_consumers_and_distributor_cover_the_total_cost(results: AnalysisResults) -> None:
    for scenario, markets in results.scenarios.items():
        for name, period in results.settlements[scenario].items():
            for market, item in zip(markets, period.years):
                shortage = max(0.0, market.demand - item.volume)
                cost = item.volume * item.mix_price
                cost += (market.demand - item.volume) * market.spot_price
                cost += shortage * max(market.spot_price, 100.0)
                paid = item.consumer_payment + item.distributor_cost
                assert paid == pytest.approx(cost * 8760), (scenario, name)


def test_risk_rankings_support_the_report(results: AnalysisResults) -> None:
    risk = {name: item.distributor_risk for name, item in results.risk.items()}
    assert min(risk, key=lambda name: risk[name].expected) == _E3
    assert min(risk, key=lambda name: risk[name].value_at_risk) == _E2
    assert min(risk, key=lambda name: risk[name].conditional_value_at_risk) == _E2
    assert max(risk, key=lambda name: risk[name].variance) == _E3
    assert min(results.risk, key=lambda n: results.risk[n].consumer_risk.expected) == _E1


def test_outputs_are_generated(results: AnalysisResults, tmp_path: Path) -> None:
    tables = export_tables(results, tmp_path)
    charts = generate_charts(results, tmp_path)
    report = build_report(results, charts, _CREST, tmp_path / "relatorio.docx")
    assert all(path.stat().st_size > 0 for path in [*tables, *charts.values(), report])
    captions = [paragraph.text for paragraph in Document(str(report)).paragraphs]
    assert sum(text.startswith("Tabela ") for text in captions) == 14
    assert sum(text.startswith("Figura ") for text in captions) == len(charts)


def test_units_stay_on_the_same_line_as_their_numbers() -> None:
    text = keep_units_together("A Estratégia 3 gasta R$ 723,2 mil no Ano 1, com 25 MWm.")
    assert (
        text == "A Estratégia\u00a03 gasta R$\u00a0723,2\u00a0mil no Ano\u00a01, com 25\u00a0MWm."
    )
