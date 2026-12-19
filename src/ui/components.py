"""Componentes visuais reutilizáveis com foco em clareza cognitiva e UI/UX."""

import html
import re
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Mapping, Sequence, Tuple

import pandas as pd
import streamlit as st

from src.ui.formatting import number

_STYLES = """
<style>
.metric-card {
    background-color: var(--secondary-background-color, rgba(148, 163, 184, 0.10));
    border: 1px solid rgba(148, 163, 184, 0.28);
    border-left: 4px solid #0284C7;
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 12px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
    min-height: 124px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.metric-label {
    font-size: 12px;
    font-weight: 700;
    color: var(--text-color);
    opacity: 0.78;
    text-transform: uppercase;
    letter-spacing: 0.45px;
}
.metric-value {
    font-size: 26px;
    font-weight: 800;
    color: var(--text-color);
    margin-top: 4px;
}
.metric-delta {
    font-size: 12.5px;
    color: var(--text-color);
    opacity: 0.84;
    font-weight: 600;
    margin-top: 5px;
    line-height: 1.35;
}
.badge-cycle {
    display: inline-block;
    background-color: rgba(2, 132, 199, 0.15);
    color: #0284C7;
    padding: 4px 12px;
    border-radius: 14px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 8px;
}
.legend-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin: 6px 0 12px 0;
}
.legend-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 700;
    background-color: rgba(148, 163, 184, 0.12);
    border: 1.5px solid;
}
.guide-box {
    background-color: rgba(139, 92, 246, 0.12);
    border: 1px solid rgba(139, 92, 246, 0.35);
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 14px;
    color: var(--text-color);
    font-size: 14px;
    line-height: 1.5;
}
.status-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    margin: 4px 0 10px 0;
}
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 700;
    background-color: rgba(2, 132, 199, 0.14);
    border: 1px solid rgba(2, 132, 199, 0.40);
    color: var(--text-color);
}
.status-pill-muted {
    background-color: rgba(148, 163, 184, 0.12);
    border-color: rgba(148, 163, 184, 0.35);
}
.vscode-terminal-box {
    background: #1e1e1e;
    border: 1px solid #3c3c3c;
    border-radius: 8px;
    overflow: hidden;
    margin: 6px 0 8px 0;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
    font-family: 'Cascadia Code', 'Fira Code', Consolas, 'Courier New', monospace;
}
.vscode-terminal-header {
    background: #252526;
    border-bottom: 1px solid #333333;
    padding: 5px 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 10.5px;
    letter-spacing: 0.06em;
    color: #cccccc;
}
.vscode-terminal-tab {
    color: #ffffff;
    font-weight: 700;
    border-bottom: 1.5px solid #38bdf8;
    padding-bottom: 2px;
}
.vscode-terminal-meta {
    color: #858585;
    font-size: 10px;
}
.vscode-terminal-body {
    max-height: 210px;
    overflow-y: auto;
    overflow-x: auto;
    padding: 8px 10px;
    display: flex;
    flex-direction: column-reverse;
    font-size: 11px;
    line-height: 1.45;
    color: #d4d4d4;
}
.vscode-term-line {
    white-space: pre-wrap;
    word-break: break-word;
    margin-bottom: 2px;
}
.vscode-term-ts { color: #6a9955; }
.vscode-term-tag { color: #4ec9b0; font-weight: 600; }
.vscode-term-ok { color: #89d185; font-weight: 600; }
</style>
"""

_COLUMN_HELP: Dict[str, str] = {
    "Posição": "Classificação pelo critério escolhido acima. Menor valor fica em 1º.",
    "Média simples (R$/MWh)": "Média dos Preços Mix anuais, com o mesmo peso para cada ano.",
    "Média ponderada (R$/MWh)": "Média dos Preços Mix ponderada pelo volume de cada ano.",
    "Custo não repassável (R$ mi)": "Custo absorvido pela distribuidora. Negativo é ganho.",
    "Pagamento (R$ mi)": "Total pago pelos consumidores no período.",
    "Sobrecontratação (R$ mi)": "Resultado da energia contratada acima de 105% da demanda.",
    "Subcontratação (R$ mi)": "Compra no PLD e penalidade quando falta energia contratada.",
    "Não repasse contratual (R$ mi)": "Parcela dos leilões A-0 e A-3 acima do limite de repasse.",
    "Custo esperado (R$ mi)": "Média do custo não repassável nos cenários simulados.",
    "VaR 5% (R$ mi)": "Maior custo fora dos 5% piores cenários.",
    "CVaR 5% (R$ mi)": "Média dos 5% piores cenários.",
}

_TERMINAL_KEY = "vscode_terminal_logs"
_MAX_TERMINAL_LINES = 120
_MANAUS = timezone(timedelta(hours=-4))


def apply_custom_styles() -> None:
    """Aplica estilos CSS limpos, legíveis e com hierarquia visual clara."""
    st.markdown(_STYLES, unsafe_allow_html=True)


def render_kpi_card(title: str, value: str, subtext: str, accent_color: str) -> None:
    """Renderiza um card de KPI com borda lateral colorida e altura uniforme."""
    st.markdown(
        f'<div class="metric-card" style="border-left-color: {accent_color};">'
        f'<div class="metric-label">{title}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-delta">{subtext}</div></div>',
        unsafe_allow_html=True,
    )


def render_color_legend(items: Sequence[Tuple[str, str]]) -> None:
    """Exibe legenda visual com texto e borda na mesma cor das linhas do gráfico."""
    pills = "".join(
        f'<span class="legend-pill" style="color: {color}; border-color: {color};">'
        f"━━ {label}</span>"
        for label, color in items
    )
    st.markdown(f'<div class="legend-strip">{pills}</div>', unsafe_allow_html=True)


def render_beginner_guide(text: str) -> None:
    """Exibe caixa explicativa amigável para leitura rápida por qualquer usuário."""
    st.markdown(f'<div class="guide-box">{text}</div>', unsafe_allow_html=True)


def render_badge(text: str) -> None:
    """Exibe um selo curto acima do título da seção."""
    st.markdown(f'<span class="badge-cycle">{text}</span>', unsafe_allow_html=True)


def render_status_strip(main: str, *others: str) -> None:
    """Exibe no topo da página os dados da análise que está na tela."""
    pills = f'<span class="status-pill">{main}</span>'
    pills += "".join(
        f'<span class="status-pill status-pill-muted">{text}</span>' for text in others
    )
    st.markdown(f'<div class="status-strip">{pills}</div>', unsafe_allow_html=True)


def render_explained_dataframe(rows: Sequence[Mapping[str, object]]) -> None:
    """Tabela com números no padrão brasileiro e explicação nas colunas."""
    frame = pd.DataFrame(rows)
    numeric = frame.select_dtypes("float").columns
    config = {
        column: st.column_config.Column(help=_COLUMN_HELP[column])
        for column in frame.columns
        if column in _COLUMN_HELP
    }
    st.dataframe(
        frame.style.format(number, subset=numeric),
        width="stretch",
        hide_index=True,
        column_config=config,
    )


def append_terminal_log(message: str) -> None:
    """Adiciona uma linha ao terminal da sessão (estilo VS Code)."""
    logs: List[str] = list(st.session_state.get(_TERMINAL_KEY, []))
    logs.append(f"[{datetime.now(_MANAUS):%H:%M:%S}] {message}")
    st.session_state[_TERMINAL_KEY] = logs[-_MAX_TERMINAL_LINES:]


def clear_terminal_logs() -> None:
    """Limpa o terminal da barra lateral."""
    st.session_state[_TERMINAL_KEY] = []
    append_terminal_log("[Terminal] Log limpo. Aguardando ações...")


def _style_terminal_line(line: str) -> str:
    escaped = html.escape(line)
    escaped = re.sub(
        r"^(\[\d{2}:\d{2}:\d{2}\])", r'<span class="vscode-term-ts">\1</span>', escaped
    )
    escaped = re.sub(
        r"(\[(?:System|Terminal|UI|MonteCarlo)\])",
        r'<span class="vscode-term-tag">\1</span>',
        escaped,
    )
    status = " vscode-term-ok" if "✅" in escaped else ""
    return f'<div class="vscode-term-line{status}">{escaped}</div>'


def render_vscode_terminal() -> None:
    """Renderiza painel de terminal estilo VS Code na barra lateral com os logs da sessão."""
    label, clear = st.columns([2.2, 1.0])
    with label:
        st.markdown("**🖥️ Terminal de Execução:**")
    with clear:
        st.button(
            "🗑️",
            key="btn_clear_vscode_terminal",
            width="stretch",
            on_click=clear_terminal_logs,
            help="Limpa o histórico visual deste terminal.",
        )
    lines = "".join(_style_terminal_line(line) for line in st.session_state.get(_TERMINAL_KEY, []))
    st.markdown(
        '<div class="vscode-terminal-box"><div class="vscode-terminal-header">'
        '<span class="vscode-terminal-tab">TERMINAL</span>'
        '<span class="vscode-terminal-meta">python • run_analysis</span></div>'
        f'<div class="vscode-terminal-body"><div>{lines}</div></div></div>',
        unsafe_allow_html=True,
    )
