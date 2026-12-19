"""Gráficos estáticos em alta resolução usados no relatório e na apresentação."""

from pathlib import Path
from typing import Callable, Dict, Mapping, Tuple

import matplotlib
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from src.core.case_data import COVERAGE_LIMIT, YEARS
from src.core.risk import tail_mean, tail_size
from src.pipelines.analysis import AnalysisResults
from src.ui.formatting import MILLION, number
from src.ui.theme import BORDER, DARK, MUTED, NAVY, STRATEGY_COLORS, STRATEGY_MARKERS

matplotlib.use("Agg")

DPI = 300
_INK = DARK
_INK_SECONDARY = MUTED
_GRID = "#E2E8F0"
_BAND = BORDER
_YEAR_LABEL = "Ano"
_COST_LABEL = "Custo não repassável (R$ milhões)"
_COST_PARTS = ("Sobrecontratação", "Subcontratação", "Não repasse\ncontratual")

_STYLE = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 9,
    "axes.edgecolor": _INK_SECONDARY,
    "axes.labelcolor": _INK,
    "axes.titlecolor": NAVY,
    "axes.titleweight": "bold",
    "text.color": _INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "axes.axisbelow": True,
    "grid.color": _GRID,
    "grid.linewidth": 0.8,
    "xtick.color": _INK_SECONDARY,
    "ytick.color": _INK_SECONDARY,
    "legend.frameon": False,
}


def _axis_number(decimals: int) -> FuncFormatter:
    return FuncFormatter(lambda value, _position: number(value, decimals))


def _save(figure: Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=DPI, facecolor="white", bbox_inches="tight")
    plt.close(figure)
    return path


def _shared_legend(figure: Figure, axes: Axes, columns: int) -> None:
    handles, labels = axes.get_legend_handles_labels()
    figure.legend(handles, labels, loc="upper center", ncol=columns, bbox_to_anchor=(0.5, 1.07))


def plot_mix(results: AnalysisResults, path: Path) -> Path:
    """Preço Mix anual das três estratégias."""
    figure, axes = plt.subplots(figsize=(6.6, 3.3))
    for color, marker, (name, mix) in zip(STRATEGY_COLORS, STRATEGY_MARKERS, results.mix.items()):
        axes.plot(
            YEARS, mix.prices, color=color, linewidth=2, marker=marker, markersize=6, label=name
        )
    axes.set_xlabel(_YEAR_LABEL)
    axes.set_ylabel("Preço Mix (R$/MWh)")
    axes.yaxis.set_major_formatter(_axis_number(0))
    axes.legend(loc="lower left")
    return _save(figure, path)


def plot_coverage(results: AnalysisResults, path: Path) -> Path:
    """Volume contratado diante da faixa de repasse em cada cenário determinístico."""
    figure, panels = plt.subplots(1, 2, figsize=(6.6, 3.2), sharey=True)
    for axes, (scenario, markets) in zip(panels, results.scenarios.items()):
        demand = np.array([market.demand for market in markets])
        axes.fill_between(
            YEARS, demand, COVERAGE_LIMIT * demand, color=_BAND, label="Faixa de 100% a 105%"
        )
        for color, marker, (name, mix) in zip(
            STRATEGY_COLORS, STRATEGY_MARKERS, results.mix.items()
        ):
            axes.plot(
                YEARS,
                mix.volumes,
                color=color,
                linewidth=2,
                marker=marker,
                markersize=4,
                label=name,
            )
        axes.set_title(scenario, fontsize=10)
        axes.set_xlabel(_YEAR_LABEL)
    panels[0].set_ylabel("MW médios")
    _shared_legend(figure, panels[0], columns=4)
    return _save(figure, path)


def plot_distributor_costs(results: AnalysisResults, path: Path) -> Path:
    """Custos não repassáveis por ano em cada cenário determinístico."""
    figure, panels = plt.subplots(1, 2, figsize=(6.6, 3.2), sharey=True)
    width = 0.26
    for axes, (scenario, by_strategy) in zip(panels, results.settlements.items()):
        for index, (color, (name, period)) in enumerate(zip(STRATEGY_COLORS, by_strategy.items())):
            positions = np.array(YEARS) + (index - 1) * width
            costs = [item.distributor_cost / MILLION for item in period.years]
            axes.bar(positions, costs, width=width * 0.9, color=color, label=name)
        axes.axhline(0, color=_INK_SECONDARY, linewidth=0.8)
        axes.set_title(scenario, fontsize=10)
        axes.set_xlabel(_YEAR_LABEL)
        axes.set_xticks(YEARS)
        axes.yaxis.set_major_formatter(_axis_number(1))
    panels[0].set_ylabel(_COST_LABEL)
    _shared_legend(figure, panels[0], columns=3)
    return _save(figure, path)


def plot_ordered_by_strategy(results: AnalysisResults, path: Path) -> Path:
    """Custos em ordem crescente, um painel por estratégia, com VaR e CVaR."""
    figure, panels = plt.subplots(3, 1, figsize=(6.6, 5.5), sharex=True, sharey=True)
    for axes, color, (name, risk) in zip(panels, STRATEGY_COLORS, results.risk.items()):
        ordered = np.sort(risk.distributor_costs) / MILLION
        tail = tail_size(ordered.size, results.config.tail_probability)
        positions = np.arange(1, ordered.size + 1)
        axes.axvspan(ordered.size - tail + 0.5, ordered.size + 0.5, color=_BAND, linewidth=0)
        axes.bar(positions, ordered, width=0.75, color=color)
        axes.axhline(0, color=_INK_SECONDARY, linewidth=0.8)
        summary = risk.distributor_risk
        _mark_level(axes, "VaR 5%", summary.value_at_risk / MILLION, "--", "top")
        _mark_level(axes, "CVaR 5%", summary.conditional_value_at_risk / MILLION, "-", "bottom")
        axes.margins(y=0.15)
        axes.set_title(name, fontsize=10, loc="left")
        axes.set_xlim(0, ordered.size + 1)
        axes.yaxis.set_major_formatter(_axis_number(0))
        axes.set_ylabel("R$ milhões")
    panels[-1].set_xlabel("Posição do cenário na ordem crescente de custo")
    figure.tight_layout()
    return _save(figure, path)


def _mark_level(axes: Axes, label: str, level: float, style: str, alignment: str) -> None:
    axes.axhline(level, color=_INK, linewidth=1.2, linestyle=style)
    offset = {"top": -4, "bottom": 4}[alignment]
    text = f"{label}: R$ {number(level)} milhões"
    axes.annotate(
        text,
        (2, level),
        xytext=(0, offset),
        textcoords="offset points",
        color=_INK,
        va=alignment,
        fontsize=8.5,
    )


def plot_ordered_comparison(results: AnalysisResults, path: Path) -> Path:
    """Curvas ordenadas das três estratégias no mesmo eixo."""
    figure, axes = plt.subplots(figsize=(6.6, 3.5))
    for color, marker, (name, risk) in zip(STRATEGY_COLORS, STRATEGY_MARKERS, results.risk.items()):
        ordered = np.sort(risk.distributor_costs) / MILLION
        position = ordered.size - tail_size(ordered.size, results.config.tail_probability)
        axes.plot(np.arange(1, ordered.size + 1), ordered, color=color, linewidth=2, label=name)
        axes.plot(
            position,
            ordered[position - 1],
            marker=marker,
            markersize=8,
            color=color,
            markeredgecolor="white",
            markeredgewidth=1.5,
        )
    axes.axhline(0, color=_INK_SECONDARY, linewidth=0.8)
    axes.set_xlabel("Posição do cenário na ordem crescente de custo")
    axes.set_ylabel(_COST_LABEL)
    axes.yaxis.set_major_formatter(_axis_number(0))
    axes.legend(loc="upper left")
    return _save(figure, path)


def plot_cost_origin(results: AnalysisResults, path: Path) -> Path:
    """Parcelas do custo na média dos cenários e na média dos piores cenários."""
    figure, panels = plt.subplots(2, 1, figsize=(6.6, 4.4), sharex=True)
    tail = tail_size(results.config.scenario_count, results.config.tail_probability)
    parts = ("overcontracting", "undercontracting", "contractual")
    width = 0.26
    for index, (color, (name, risk)) in enumerate(zip(STRATEGY_COLORS, results.risk.items())):
        values = [getattr(risk, part) / MILLION for part in parts]
        positions = np.arange(len(parts)) + (index - 1) * width
        levels = (
            [float(value.mean()) for value in values],
            [tail_mean(risk.distributor_costs, value, tail) for value in values],
        )
        for axes, heights in zip(panels, levels):
            bars = axes.bar(positions, heights, width=width * 0.9, color=color, label=name)
            axes.bar_label(bars, [number(height) for height in heights], padding=2, fontsize=8.5)
    titles = ("Média dos cenários", f"Média dos {tail} piores cenários")
    for axes, title in zip(panels, titles):
        axes.axhline(0, color=_INK_SECONDARY, linewidth=0.8)
        axes.margins(y=0.18)
        axes.set_title(title, fontsize=10, loc="left")
        axes.set_ylabel("R$ milhões")
        axes.yaxis.set_major_formatter(_axis_number(1))
    panels[-1].set_xticks(range(len(parts)), _COST_PARTS)
    figure.tight_layout()
    _shared_legend(figure, panels[0], columns=3)
    return _save(figure, path)


def generate_slide_charts(results: AnalysisResults, directory: Path) -> Mapping[str, Path]:
    """Gera os gráficos do relatório e o diagnóstico de custos usado só na apresentação."""
    charts = dict(generate_charts(results, directory))
    with plt.rc_context(_STYLE):
        charts["origin"] = plot_cost_origin(results, directory / "diagnostico_custos.png")
    return charts


def generate_charts(results: AnalysisResults, directory: Path) -> Mapping[str, Path]:
    """Gera todos os gráficos do relatório."""
    plotters: Dict[str, Tuple[Callable[[AnalysisResults, Path], Path], str]] = {
        "mix": (plot_mix, "item1_preco_mix.png"),
        "coverage": (plot_coverage, "item2_cobertura.png"),
        "distributor": (plot_distributor_costs, "item2_custos_nao_repassaveis.png"),
        "ordered": (plot_ordered_by_strategy, "item3_custos_ordenados_var_cvar.png"),
        "comparison": (plot_ordered_comparison, "item3_curvas_comparadas.png"),
    }
    with plt.rc_context(_STYLE):
        return {
            key: plotter(results, directory / filename)
            for key, (plotter, filename) in plotters.items()
        }
