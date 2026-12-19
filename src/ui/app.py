"""Aplicação monolítica em Python (Streamlit) do trabalho de contratação de energia."""

import time
from pathlib import Path
from typing import Any, List, Mapping, Tuple

import plotly.graph_objects as go
import streamlit as st

from src.pipelines.analysis import AnalysisResults, run_analysis
from src.pipelines.audit import RESULTS_PATH, check_payload
from src.pipelines.monte_carlo import SimulationConfig
from src.ui import interactive_charts as charts
from src.ui.components import (
    append_terminal_log,
    apply_custom_styles,
    render_badge,
    render_beginner_guide,
    render_color_legend,
    render_explained_dataframe,
    render_kpi_card,
    render_status_strip,
    render_vscode_terminal,
)
from src.ui.formatting import number
from src.ui.views import MIX, SIMULATION, Criterion, View, build_views
from src.ui.workbench import CONFIG_KEY, VIEW_KEY, render_workbench
from src.utils.json_io import read_json

_ROOT = Path(__file__).resolve().parents[2]
_REPORT_NAME = "Relatorio_PGENE585_Aldair_Azevedo"
_SLIDES_NAME = "Apresentacao_PGENE585_Aldair_Azevedo"
_SLIDES_PATH = "presentation/slides_apresentacao"
_MAIN_PAGE = "Contratação e Risco (PGENE585)"
_AUDIT_PAGE = "Auditoria Técnica (JSON)"
_LOGGED_KEY = "logged_config"
_WORD_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
_SLIDES_MIME = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
_PDF_MIME = "application/pdf"
_CSV_MIME = "text/csv"
_DOWNLOADS = (
    ("📄 Relatório Final (PDF)", f"report/{_REPORT_NAME}.pdf", f"{_REPORT_NAME}.pdf", _PDF_MIME),
    (
        "📝 Relatório Editável (DOCX)",
        f"report/{_REPORT_NAME}.docx",
        f"{_REPORT_NAME}.docx",
        _WORD_MIME,
    ),
    (
        "📊 Slides da Apresentação (PDF)",
        f"{_SLIDES_PATH}.pdf",
        f"{_SLIDES_NAME}.pdf",
        _PDF_MIME,
    ),
    ("📑 Slides Editáveis (PPTX)", f"{_SLIDES_PATH}.pptx", f"{_SLIDES_NAME}.pptx", _SLIDES_MIME),
    ("💲 Item 1: Preço Mix (CSV)", "results/item1_preco_mix.csv", "item1_preco_mix.csv", _CSV_MIME),
    ("🏢 Item 2: Cenários (CSV)", "results/item2_cenarios.csv", "item2_cenarios.csv", _CSV_MIME),
    (
        "🎲 Item 3: Risco (CSV)",
        "results/item3_estatisticas_risco.csv",
        "item3_estatisticas_risco.csv",
        _CSV_MIME,
    ),
    ("📋 Auditoria (JSON)", RESULTS_PATH.as_posix(), RESULTS_PATH.name, "application/json"),
    ("📖 Metodologia (MD)", "docs/METODOLOGIA.md", "METODOLOGIA.md", "text/markdown"),
)


@st.cache_data(show_spinner="Calculando os cenários...", max_entries=32)
def load_results(config: SimulationConfig) -> Tuple[AnalysisResults, float]:
    """Executa a análise e devolve também a duração em milissegundos."""
    start = time.perf_counter()
    results = run_analysis(config, robustness_seeds=0)
    return results, (time.perf_counter() - start) * 1000


def _log_run(config: SimulationConfig, elapsed: float) -> None:
    if _LOGGED_KEY not in st.session_state:
        append_terminal_log("[System] Sessão iniciada")
    if st.session_state.get(_LOGGED_KEY) != config:
        st.session_state[_LOGGED_KEY] = config
        append_terminal_log(
            f"[MonteCarlo] ✅ {config.scenario_count} cenários · semente={config.seed} · "
            f"{number(elapsed, 0)} ms"
        )


def _render_downloads() -> None:
    """Central de Downloads sob demanda, para evitar tráfego extra em cada clique."""
    st.markdown("---")
    st.markdown("**📥 Central de Downloads:**")
    with st.expander("📦 Baixar Relatório, Apresentação e Dados", expanded=False):
        ready = st.toggle(
            "🔓 Preparar arquivos para download",
            key="sidebar_load_downloads",
            help="Carrega os arquivos (PDF, DOCX, PPTX, CSV, JSON e MD) apenas quando necessário.",
        )
        if not ready:
            st.caption("Ative acima para liberar os downloads (PDF, DOCX, PPTX, CSV, JSON e MD).")
            return
        for label, relative_path, name, mime in _DOWNLOADS:
            path = _ROOT / relative_path
            if path.exists():
                st.download_button(
                    label, path.read_bytes(), file_name=name, mime=mime, width="stretch"
                )


def _render_sidebar() -> str:
    with st.sidebar:
        st.markdown("### ⚡ PGENE585 - PPGEE / UFAM")
        st.caption("Transição Energética Sustentável e Mercados de Energia")
        st.markdown("**Aluno:** Aldair da Silva Azevedo  \n**Prof. Dr.:** Kenny Vinente")
        st.markdown("---")
        page = st.selectbox("Navegação do Módulo", (_MAIN_PAGE, _AUDIT_PAGE))
        _render_downloads()
        st.markdown("---")
        render_vscode_terminal()
        st.markdown("---")
        st.caption(
            "Trabalho da disciplina: **Contratação de Energia de uma Distribuidora**, com Preço "
            "Mix, custos não repassáveis, VaR e CVaR."
        )
    return page


def _select_view(key: str, label: str) -> None:
    st.session_state[VIEW_KEY] = key
    append_terminal_log(f"[UI] Análise aberta: {label}")


def _render_view_bar(views: Mapping[str, View], active: View) -> None:
    for column, view in zip(st.columns(len(views)), views.values()):
        is_active = view.key == active.key
        column.button(
            f"{'✅' if is_active else '🔀'} {view.button}",
            key=f"btn_view_{view.key}",
            type="primary" if is_active else "secondary",
            width="stretch",
            help=view.protocol,
            on_click=_select_view,
            args=(view.key, view.title),
        )
    st.caption(f"📐 **Análise ativa ({active.title}):** {active.protocol}")


def _render_kpi_cards(view: View, criterion: Criterion) -> None:
    best = criterion.ranking[0]
    for column, indicator in zip(st.columns(len(view.indicators)), view.indicators):
        with column:
            render_kpi_card(
                indicator.title,
                indicator.template.format(number(indicator.values[best])),
                f"🏆 {best} · {indicator.note}",
                charts.COLOR_PALETTE[best],
            )


def _render_visibility_controls(view: View, criterion: Criterion) -> List[str]:
    focus = st.toggle(
        "🎯 Focar apenas na estratégia em 1º lugar (esconde as demais)", key=f"focus_{view.key}"
    )
    if focus:
        return [criterion.ranking[0]]
    visible = []
    for position, (column, name) in enumerate(
        zip(st.columns(len(criterion.ranking)), criterion.ranking), start=1
    ):
        prefix = "🏆 1º" if position == 1 else f"{position}º"
        if column.checkbox(f"{prefix} {name}", value=True, key=f"show_{view.key}_{name}"):
            visible.append(name)
    return visible


def _build_chart(results: AnalysisResults, view: View, visible: List[str]) -> go.Figure:
    if view.key == MIX:
        return charts.build_mix_chart(results.mix, visible)
    if view.key == SIMULATION:
        return charts.build_simulation_chart(results.risk, results.config.tail_probability, visible)
    return charts.build_scenario_chart(
        results.settlements[view.key], results.mix, results.scenarios[view.key], visible
    )


def _render_chart_section(results: AnalysisResults, view: View, criterion: Criterion) -> None:
    st.markdown("#### 2️⃣ Gráfico & Comparação Visual")
    with st.container(border=True):
        render_color_legend(
            [
                (
                    f"{'🏆 ' if position == 1 else ''}{position}º · {name} ({criterion.text(name)})",
                    charts.COLOR_PALETTE[name],
                )
                for position, name in enumerate(criterion.ranking, start=1)
            ]
        )
        visible = _render_visibility_controls(view, criterion)
        st.plotly_chart(_build_chart(results, view, visible), width="stretch")


def _render_main_page(results: AnalysisResults) -> None:
    st.title("⚡ Contratação de Energia de uma Distribuidora — Custos e Risco")
    views = build_views(results)
    view = views.get(st.session_state.get(VIEW_KEY, MIX), views[MIX])
    render_status_strip(
        f"🧪 Semente Ativa: {results.config.seed}", f"📌 {view.title}", "🏢 3 estratégias"
    )
    _render_view_bar(views, view)
    if results.config != SimulationConfig():
        st.warning("O laboratório alterou a simulação. O Item 3 difere do relatório.")
    render_beginner_guide(view.guide)

    st.markdown("#### 1️⃣ Critério de Classificação & Indicadores da Melhor Estratégia")
    labels = {criterion.label: criterion for criterion in view.criteria}
    chosen: Any = st.radio(
        "🏅 Critério de Classificação:",
        list(labels),
        horizontal=True,
        key=f"criterion_{view.key}",
        captions=[criterion.description for criterion in view.criteria],
    )
    criterion = labels[chosen]
    _render_kpi_cards(view, criterion)
    _render_chart_section(results, view, criterion)

    st.markdown("#### 🎯 Classificação das Estratégias")
    render_explained_dataframe(view.table(criterion))
    st.caption(
        "💡 **Guia rápido:** em todos os critérios, menor é melhor. Custo negativo é ganho da "
        "distribuidora."
    )
    render_workbench(results, views, view.key)


def _render_audit_page() -> None:
    st.title("📋 Auditoria Técnica dos Resultados (JSON)")
    st.markdown(f"Inspeção direta do arquivo `{RESULTS_PATH.as_posix()}`.")
    render_badge("PGENE585 • Contratação de Energia")
    official, _elapsed = load_results(SimulationConfig())
    mismatches = check_payload(official, _ROOT)
    if mismatches:
        st.error("Valores diferentes do novo cálculo: " + ", ".join(mismatches))
    else:
        st.success("O arquivo gravado é igual ao resultado calculado agora pelo aplicativo.")
    st.json(read_json(_ROOT / RESULTS_PATH), expanded=2)


def main() -> None:
    """Função principal de renderização do dashboard."""
    st.set_page_config(
        page_title="PGENE585 - Contratação de Energia e Risco",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_custom_styles()
    config = st.session_state.get(CONFIG_KEY, SimulationConfig())
    results, elapsed = load_results(config)
    _log_run(config, elapsed)
    if _render_sidebar() == _AUDIT_PAGE:
        _render_audit_page()
    else:
        _render_main_page(results)
