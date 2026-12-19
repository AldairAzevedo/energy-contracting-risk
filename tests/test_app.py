"""Testes do aplicativo Streamlit e dos seus modelos de exibição."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.core.case_data import YEARS
from src.pipelines.analysis import AnalysisResults
from src.ui import interactive_charts as charts
from src.ui.views import MIX, SIMULATION, build_views

_ENTRY = str(Path(__file__).resolve().parent.parent / "streamlit_app.py")
_FIRST_SCENARIO = "Cenário 1"
_FIRST_STRATEGY = "Estratégia 1"


@pytest.fixture(name="app")
def fixture_app() -> AppTest:
    """Aplicativo aberto na página inicial."""
    return AppTest.from_file(_ENTRY, default_timeout=60).run()


def _page_text(app: AppTest) -> str:
    return " ".join(item.value for item in app.markdown)


def _open(app: AppTest, view: str) -> AppTest:
    return app.button(key=f"btn_view_{view}").click().run()


@pytest.mark.parametrize("view", [MIX, _FIRST_SCENARIO, "Cenário 2", SIMULATION])
def test_every_view_opens_without_errors(app: AppTest, view: str) -> None:
    """Cada botão da barra superior abre a análise correspondente."""
    assert not _open(app, view).exception


def test_audit_page_confirms_saved_json(app: AppTest) -> None:
    """A auditoria compara o JSON gravado com um novo cálculo."""
    app.sidebar.selectbox[0].select("Auditoria Técnica (JSON)").run()
    assert not app.exception
    assert len(app.success) == 1


def test_simulation_starts_with_report_values(app: AppTest) -> None:
    """Sem alterar parâmetros, o aplicativo mostra os números do relatório."""
    _open(app, SIMULATION)
    assert not app.warning
    for value in ("R$ 1,74 mi", "R$ 2,58 mi", "R$ 10,46 mi"):
        assert value in _page_text(app)


def test_criterion_changes_the_best_strategy(app: AppTest) -> None:
    """Pelo CVaR, a primeira colocada passa a ser a Estratégia 2."""
    _open(app, SIMULATION)
    app.radio(key=f"criterion_{SIMULATION}").set_value("🔥 CVaR 5%").run()
    assert "1º · Estratégia 2 (R$ 8,82 mi)" in _page_text(app)


def test_laboratory_recalculates_and_can_be_restored(app: AppTest) -> None:
    """Aplicar outra semente avisa o usuário, e restaurar volta ao enunciado."""
    app.number_input(key="lab_seed").set_value(1)
    submit = next(item for item in app.button if "Aplicar" in item.label)
    submit.click().run()
    assert not app.exception
    assert len(app.warning) == 1
    restore = next(item for item in app.button if "Restaurar" in item.label)
    restore.click().run()
    assert not app.exception
    assert not app.warning


def test_focus_and_hidden_strategies_keep_the_page_working(app: AppTest) -> None:
    """Focar na primeira ou esconder todas as estratégias não gera erro."""
    _open(app, SIMULATION)
    for name in charts.COLOR_PALETTE:
        app.checkbox(key=f"show_{SIMULATION}_{name}").uncheck()
    assert not app.run().exception
    assert not app.toggle(key=f"focus_{SIMULATION}").set_value(True).run().exception


def test_views_rank_strategies_as_in_the_report(official_results: AnalysisResults) -> None:
    """Classificação da distribuidora e dos consumidores em cada item."""
    views = build_views(official_results)
    best = {key: [item.ranking[0][-1] for item in view.criteria] for key, view in views.items()}
    assert best == {
        MIX: ["1", "1"],
        _FIRST_SCENARIO: ["3", "1"],
        "Cenário 2": ["3", "1"],
        SIMULATION: ["3", "2", "2", "1"],
    }


def test_charts_plot_calculated_values(official_results: AnalysisResults) -> None:
    """Os gráficos usam os mesmos valores das tabelas e respeitam a seleção."""
    mix = charts.build_mix_chart(official_results.mix, [_FIRST_STRATEGY])
    costs = charts.build_scenario_chart(
        official_results.settlements[_FIRST_SCENARIO],
        official_results.mix,
        official_results.scenarios[_FIRST_SCENARIO],
        [_FIRST_STRATEGY],
    )
    bars = [trace for trace in costs.data if trace.type == "bar"]
    assert tuple(mix.data[0].y) == official_results.mix[_FIRST_STRATEGY].prices
    assert len(bars) == 1
    assert len(bars[0].x) == len(YEARS)
    assert sum(bars[0].y) == pytest.approx(1.4024, abs=1e-4)
