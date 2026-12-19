"""Bancada de análise: diagnóstico, laboratório de parâmetros e comparação dos itens."""

from typing import Dict, List, Mapping

import streamlit as st

from src.core.case_data import STRATEGY_VOLUMES, YEARS
from src.pipelines.analysis import AnalysisResults
from src.pipelines.monte_carlo import SimulationConfig
from src.ui import interactive_charts as charts
from src.ui.components import append_terminal_log, render_explained_dataframe
from src.ui.formatting import MILLION
from src.ui.views import MIX, SIMULATION, View

CONFIG_KEY = "simulation_config"
VIEW_KEY = "active_view"
_FEEDBACK_KEY = "lab_feedback"
_STRATEGY = "Estratégia"
_YEAR = "Ano"
_COUNTS = (100, 200, 500, 1000)


def render_workbench(results: AnalysisResults, views: Mapping[str, View], active: str) -> None:
    """Seção com as três abas de apoio."""
    st.markdown("---")
    st.markdown("## 🔬 3️⃣ Bancada de Análise")
    feedback = st.session_state.pop(_FEEDBACK_KEY, None)
    if feedback:
        st.success(feedback)
    diagnosis, laboratory, comparison = st.tabs(
        [
            "🎓 Diagnóstico (de onde vem o resultado)",
            "🧪 Laboratório de Parâmetros (testar hipóteses)",
            "🗄️ Comparação dos Itens",
        ]
    )
    with diagnosis:
        _render_diagnosis(results, active)
    with laboratory:
        _render_laboratory(results.config)
    with comparison:
        _render_comparison(views)


def _render_diagnosis(results: AnalysisResults, active: str) -> None:
    if active == MIX:
        _diagnose_mix(results)
    elif active == SIMULATION:
        _diagnose_simulation(results)
    else:
        _diagnose_scenario(results, active)


def _diagnose_mix(results: AnalysisResults) -> None:
    st.info("**Para que serve esta aba:** mostra os valores de cada ano por trás do gráfico.")
    prices, volumes = st.tabs(["Preço Mix (R$/MWh)", "Volume contratado (MWm)"])
    with prices:
        render_explained_dataframe(
            [
                {_STRATEGY: name, **{f"{_YEAR} {y}": p for y, p in zip(YEARS, item.prices)}}
                for name, item in results.mix.items()
            ]
        )
    with volumes:
        render_explained_dataframe(
            [
                {_STRATEGY: name, **{f"{_YEAR} {y}": v for y, v in zip(YEARS, item.volumes)}}
                for name, item in results.mix.items()
            ]
        )


def _diagnose_scenario(results: AnalysisResults, scenario: str) -> None:
    st.info(
        "**Para que serve esta aba:** separa o custo da distribuidora em sobrecontratação, "
        "subcontratação e limite de repasse dos leilões, e mostra os valores de cada ano."
    )
    settlements = results.settlements[scenario]
    st.plotly_chart(charts.build_composition_chart(settlements), width="stretch")
    strategy = st.selectbox("Estratégia detalhada por ano", list(settlements))
    render_explained_dataframe(
        [
            {
                _YEAR: str(market.year),
                "Demanda (MWm)": market.demand,
                "PLD (R$/MWh)": market.spot_price,
                "Sobrecontratação (R$ mi)": item.overcontracting / MILLION,
                "Subcontratação (R$ mi)": item.undercontracting / MILLION,
                "Não repasse contratual (R$ mi)": item.contractual / MILLION,
                "Custo não repassável (R$ mi)": item.distributor_cost / MILLION,
                "Pagamento (R$ mi)": item.consumer_payment / MILLION,
            }
            for market, item in zip(results.scenarios[scenario], settlements[strategy].years)
        ]
    )


def _diagnose_simulation(results: AnalysisResults) -> None:
    st.info(
        "**Para que serve esta aba:** mostra os cenários de uma estratégia por vez, com o VaR e o "
        "CVaR marcados. Barra negativa é ganho da distribuidora."
    )
    strategy = st.selectbox("Estratégia exibida", list(results.risk))
    figure = charts.build_ordered_chart(
        strategy, results.risk[strategy], results.config.tail_probability
    )
    st.plotly_chart(figure, width="stretch")


def _apply_config(config: SimulationConfig, message: str) -> None:
    st.session_state[CONFIG_KEY] = config
    st.session_state[VIEW_KEY] = SIMULATION
    st.session_state[_FEEDBACK_KEY] = message
    append_terminal_log(f"[UI] {message}")


def _apply_form() -> None:
    state = st.session_state
    config = SimulationConfig(
        scenario_count=int(state["lab_count"]),
        seed=int(state["lab_seed"]),
        spot_mean=float(state["lab_mean"]),
        spot_std=float(state["lab_std"]),
    )
    _apply_config(config, "Simulação recalculada com os parâmetros do laboratório.")


def _restore_official() -> None:
    official = SimulationConfig()
    st.session_state["lab_count"] = official.scenario_count
    st.session_state["lab_seed"] = official.seed
    st.session_state["lab_mean"] = official.spot_mean
    st.session_state["lab_std"] = official.spot_std
    _apply_config(official, "Parâmetros do enunciado restaurados.")


def _render_laboratory(config: SimulationConfig) -> None:
    st.info(
        "**Para que serve esta aba:** altere a simulação do Item 3 e veja se a melhor estratégia "
        "muda. Os Itens 1 e 2 usam dados fixos do enunciado e não são afetados."
    )
    defaults = {
        "lab_count": config.scenario_count,
        "lab_seed": config.seed,
        "lab_mean": config.spot_mean,
        "lab_std": config.spot_std,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)
    with st.form("laboratory"):
        count, seed, mean, std = st.columns(4)
        count.selectbox("🎲 Cenários", _COUNTS, key="lab_count")
        seed.number_input("🌱 Semente", 0, 99999, key="lab_seed")
        mean.number_input("💲 PLD médio (R$/MWh)", 60.0, 300.0, step=5.0, key="lab_mean")
        std.number_input("📈 Desvio do PLD (R$/MWh)", 0.0, 100.0, step=1.0, key="lab_std")
        st.form_submit_button(
            "🚀 Aplicar e Simular", type="primary", width="stretch", on_click=_apply_form
        )
    st.button("↩️ Restaurar parâmetros do enunciado", on_click=_restore_official)


def _render_comparison(views: Mapping[str, View]) -> None:
    st.info(
        "**Para que serve esta aba:** reúne a melhor estratégia de cada item e critério, para "
        "comparar a distribuidora e os consumidores."
    )
    rows: List[Dict[str, object]] = [
        {
            "Análise": view.title,
            "Critério": criterion.label,
            "Melhor estratégia": f"🏆 {criterion.ranking[0]}",
            **{name: criterion.text(name) for name in STRATEGY_VOLUMES},
        }
        for view in views.values()
        for criterion in view.criteria
    ]
    render_explained_dataframe(rows)
