"""Gráficos interativos (Plotly), com fundo transparente para os temas claro e escuro."""

from typing import Collection, Dict, List, Mapping, Sequence

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.core.case_data import COVERAGE_LIMIT, STRATEGY_VOLUMES, YEARS
from src.core.risk import tail_size
from src.core.settlement import YearMarket
from src.pipelines.deterministic import MixResult, PeriodSettlement
from src.pipelines.monte_carlo import StrategyRisk
from src.ui.formatting import MILLION, number
from src.ui.theme import APP_DEMAND, APP_RISK, APP_STRATEGY_COLORS

COLOR_PALETTE: Dict[str, str] = dict(zip(STRATEGY_VOLUMES, APP_STRATEGY_COLORS))
SYMBOLS: Dict[str, str] = dict(zip(STRATEGY_VOLUMES, ("circle", "square", "diamond")))

_TRANSPARENT = "rgba(0, 0, 0, 0)"
_GRID = "rgba(148, 163, 184, 0.22)"
_TAIL = "rgba(239, 68, 68, 0.12)"
_COST_HOVER = "R$ %{y:,.2f} milhões"
_VOLUME_HOVER = "%{y:,.2f} MWm"
_YEAR = "Ano"
_COST_AXIS = "R$ milhões"
_ORDER_AXIS = "Posição do cenário na ordem crescente de custo"


def _apply_layout(figure: go.Figure, height: int) -> go.Figure:
    figure.update_layout(
        separators=",.",
        hovermode="x unified",
        height=height,
        paper_bgcolor=_TRANSPARENT,
        plot_bgcolor=_TRANSPARENT,
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0, "traceorder": "normal"},
    )
    figure.update_xaxes(gridcolor=_GRID)
    figure.update_yaxes(gridcolor=_GRID, zerolinecolor=_GRID)
    return figure


def _two_rows(top: str, bottom: str) -> go.Figure:
    figure = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08, row_heights=[0.58, 0.42]
    )
    figure.update_yaxes(title_text=top, row=1, col=1)
    figure.update_yaxes(title_text=bottom, row=2, col=1)
    figure.update_xaxes(title_text=_YEAR, tickvals=list(YEARS), row=2, col=1)
    return figure


def _add_line(
    figure: go.Figure, name: str, values: Sequence[float], hover: str, row: int, legend: bool
) -> None:
    figure.add_scatter(
        x=YEARS,
        y=list(values),
        name=name,
        legendgroup=name,
        showlegend=legend,
        mode="lines+markers",
        line={"color": COLOR_PALETTE[name], "width": 2.2},
        marker={"symbol": SYMBOLS[name], "size": 8},
        hovertemplate=hover,
        row=row,
        col=1,
    )


def build_mix_chart(mix: Mapping[str, MixResult], visible: Collection[str]) -> go.Figure:
    """Preço Mix e volume contratado por ano."""
    figure = _two_rows("Preço Mix (R$/MWh)", "Volume (MWm)")
    for name, item in mix.items():
        if name in visible:
            _add_line(figure, name, item.prices, "%{y:,.2f} R$/MWh", row=1, legend=True)
            _add_line(figure, name, item.volumes, _VOLUME_HOVER, row=2, legend=False)
    return _apply_layout(figure, 560)


def build_scenario_chart(
    settlements: Mapping[str, PeriodSettlement],
    mix: Mapping[str, MixResult],
    markets: Sequence[YearMarket],
    visible: Collection[str],
) -> go.Figure:
    """Custo não repassável por ano e contratação diante da faixa de 100% a 105%."""
    figure = _two_rows(f"Custo ({_COST_AXIS})", "Contratação (MWm)")
    _add_band(figure, [market.demand for market in markets])
    for name, period in settlements.items():
        if name not in visible:
            continue
        figure.add_bar(
            x=YEARS,
            y=[item.distributor_cost / MILLION for item in period.years],
            name=name,
            legendgroup=name,
            marker_color=COLOR_PALETTE[name],
            hovertemplate=_COST_HOVER,
            row=1,
            col=1,
        )
        _add_line(figure, name, mix[name].volumes, _VOLUME_HOVER, row=2, legend=False)
    figure.update_layout(bargap=0.25, bargroupgap=0.08)
    return _apply_layout(figure, 620)


def _add_band(figure: go.Figure, demand: List[float]) -> None:
    style = {"mode": "lines", "hovertemplate": _VOLUME_HOVER, "row": 2, "col": 1}
    figure.add_scatter(
        x=YEARS, y=demand, name="Demanda", line={"color": APP_DEMAND, "width": 1.8}, **style
    )
    figure.add_scatter(
        x=YEARS,
        y=[COVERAGE_LIMIT * value for value in demand],
        name="Faixa até 105%",
        line={"color": APP_DEMAND, "width": 1, "dash": "dot"},
        fill="tonexty",
        fillcolor="rgba(139, 92, 246, 0.18)",
        **style,
    )


def build_simulation_chart(
    risk: Mapping[str, StrategyRisk], tail_probability: float, visible: Collection[str]
) -> go.Figure:
    """Curvas de custo ordenado, com a cauda destacada e o VaR marcado."""
    figure = go.Figure()
    for name, item in risk.items():
        if name not in visible:
            continue
        ordered = np.sort(item.distributor_costs) / MILLION
        position = ordered.size - tail_size(ordered.size, tail_probability)
        figure.add_scatter(
            x=np.arange(1, ordered.size + 1),
            y=ordered,
            name=name,
            mode="lines",
            line={"color": COLOR_PALETTE[name], "width": 2.2},
            hovertemplate=_COST_HOVER,
        )
        figure.add_scatter(
            x=[position],
            y=[ordered[position - 1]],
            name=f"VaR {name}",
            showlegend=False,
            mode="markers",
            marker={"color": COLOR_PALETTE[name], "symbol": SYMBOLS[name], "size": 11},
            hoverinfo="skip",
        )
    if visible:
        _shade_tail(figure, next(iter(risk.values())).distributor_costs.size, tail_probability)
    figure.update_xaxes(title_text=_ORDER_AXIS)
    figure.update_yaxes(title_text=f"Custo não repassável ({_COST_AXIS})")
    return _apply_layout(figure, 500)


def build_ordered_chart(name: str, item: StrategyRisk, tail_probability: float) -> go.Figure:
    """Custos ordenados de uma estratégia, com VaR e CVaR."""
    ordered = np.sort(item.distributor_costs) / MILLION
    figure = go.Figure()
    figure.add_bar(
        x=np.arange(1, ordered.size + 1),
        y=ordered,
        marker_color=COLOR_PALETTE[name],
        hovertemplate=_COST_HOVER + "<extra></extra>",
    )
    _shade_tail(figure, ordered.size, tail_probability)
    summary = item.distributor_risk
    levels = (
        ("VaR", summary.value_at_risk, "dash", "bottom left"),
        ("CVaR", summary.conditional_value_at_risk, "solid", "top left"),
    )
    for label, level, dash, position in levels:
        figure.add_hline(
            y=level / MILLION,
            line={"color": APP_RISK, "width": 1.8, "dash": dash},
            annotation_text=f"{label}: R$ {number(level / MILLION)} milhões",
            annotation_position=position,
        )
    figure.update_xaxes(title_text=_ORDER_AXIS)
    figure.update_yaxes(title_text=_COST_AXIS)
    return _apply_layout(figure, 420)


def build_composition_chart(settlements: Mapping[str, PeriodSettlement]) -> go.Figure:
    """Parcelas do custo não repassável no período, por estratégia."""
    parts = {
        "Sobrecontratação": [item.overcontracting_total for item in settlements.values()],
        "Subcontratação": [item.undercontracting_total for item in settlements.values()],
        "Não repasse contratual": [item.contractual_total for item in settlements.values()],
    }
    figure = go.Figure()
    for index, name in enumerate(settlements):
        figure.add_bar(
            x=list(parts),
            y=[values[index] / MILLION for values in parts.values()],
            name=name,
            marker_color=COLOR_PALETTE[name],
            hovertemplate=_COST_HOVER,
        )
    figure.update_layout(bargap=0.25, bargroupgap=0.08)
    figure.update_yaxes(title_text=_COST_AXIS)
    return _apply_layout(figure, 420)


def _shade_tail(figure: go.Figure, size: int, tail_probability: float) -> None:
    figure.add_vrect(
        x0=size - tail_size(size, tail_probability) + 0.5,
        x1=size + 0.5,
        fillcolor=_TAIL,
        line_width=0,
        layer="below",
    )
