"""Modelos de exibição do aplicativo: critérios, indicadores e tabelas de cada análise."""

from dataclasses import dataclass
from typing import Dict, List, Mapping, Tuple

from src.pipelines.analysis import AnalysisResults
from src.ui.formatting import MILLION, number

MIX = "mix"
SIMULATION = "simulation"
_MILLIONS = "R$ {} mi"
_PRICE = "{} R$/MWh"
_CONSUMERS = "👥 Consumidores (menor pagamento)"
_MEDALS = ("🏆 1º Lugar", "🥈 2º Lugar", "🥉 3º Lugar")


@dataclass(frozen=True)
class Criterion:
    """Critério de classificação: quanto menor o valor, melhor."""

    label: str
    description: str
    values: Mapping[str, float]
    template: str

    @property
    def ranking(self) -> Tuple[str, ...]:
        """Estratégias da melhor para a pior."""
        return tuple(sorted(self.values, key=self.values.__getitem__))

    def text(self, strategy: str) -> str:
        """Valor formatado de uma estratégia."""
        return self.template.format(number(self.values[strategy]))


@dataclass(frozen=True)
class Indicator:
    """Cartão de indicador com o valor de cada estratégia."""

    title: str
    note: str
    values: Mapping[str, float]
    template: str


@dataclass(frozen=True)
class View:
    """Uma das análises da barra superior."""

    key: str
    button: str
    title: str
    protocol: str
    guide: str
    criteria: Tuple[Criterion, ...]
    indicators: Tuple[Indicator, ...]
    columns: Mapping[str, Mapping[str, float]]

    def table(self, criterion: Criterion) -> List[Dict[str, object]]:
        """Linhas da classificação, da melhor para a pior estratégia."""
        return [
            {
                "Posição": _MEDALS[position],
                "Estratégia": name,
                **{column: values[name] for column, values in self.columns.items()},
            }
            for position, name in enumerate(criterion.ranking)
        ]


def build_views(results: AnalysisResults) -> Dict[str, View]:
    """Todas as análises, na ordem do enunciado."""
    views = [_mix_view(results)]
    views += [_scenario_view(results, scenario) for scenario in results.scenarios]
    views.append(_simulation_view(results))
    return {view.key: view for view in views}


def _mix_view(results: AnalysisResults) -> View:
    simple = {name: item.simple_average for name, item in results.mix.items()}
    weighted = {name: item.weighted_average for name, item in results.mix.items()}
    lowest = {name: min(item.prices) for name, item in results.mix.items()}
    highest = {name: max(item.prices) for name, item in results.mix.items()}
    return View(
        key=MIX,
        button="Item 1 · Preço Mix",
        title="Item 1: Preço Mix",
        protocol=(
            "Preço médio dos contratos vigentes em cada ano, ponderado pelo volume, "
            "nos Anos 0 a 5."
        ),
        guide=(
            "<b>Como interpretar:</b> o gráfico de cima mostra quanto custa, em média, cada MWh "
            "contratado. O de baixo mostra o volume contratado por ano.<br>"
            "<b>Quem ganha com um Preço Mix menor?</b> Os consumidores, que pagam a energia "
            "contratada, e a distribuidora, que fica menos exposta a limites de repasse."
        ),
        criteria=(
            Criterion("📐 Média simples dos anos", "Cada ano tem o mesmo peso.", simple, _PRICE),
            Criterion(
                "⚖️ Média ponderada pelo volume",
                "Anos com mais energia contratada pesam mais.",
                weighted,
                _PRICE,
            ),
        ),
        indicators=(
            Indicator("Média simples (menor = melhor)", "Anos 0 a 5", simple, _PRICE),
            Indicator("Média ponderada (menor = melhor)", "Peso: volume", weighted, _PRICE),
            Indicator("Menor preço anual", "Melhor ano da estratégia", lowest, _PRICE),
            Indicator("Maior preço anual", "Pior ano da estratégia", highest, _PRICE),
        ),
        columns={
            "Média simples (R$/MWh)": simple,
            "Média ponderada (R$/MWh)": weighted,
            "Menor preço (R$/MWh)": lowest,
            "Maior preço (R$/MWh)": highest,
        },
    )


def _scenario_view(results: AnalysisResults, scenario: str) -> View:
    settlements = results.settlements[scenario]
    cost = {name: item.distributor_total / MILLION for name, item in settlements.items()}
    payment = {name: item.consumer_total / MILLION for name, item in settlements.items()}
    over = {name: item.overcontracting_total / MILLION for name, item in settlements.items()}
    under = {name: item.undercontracting_total / MILLION for name, item in settlements.items()}
    contract = {name: item.contractual_total / MILLION for name, item in settlements.items()}
    return View(
        key=scenario,
        button=f"Item 2 · {scenario}",
        title=f"Item 2: {scenario}",
        protocol=f"Demanda e PLD do {scenario} do enunciado, somando os Anos 0 a 5.",
        guide=(
            "<b>Como interpretar:</b> as barras mostram o custo que a distribuidora não pode "
            "repassar em cada ano. Barra negativa é ganho.<br>"
            "<b>E a faixa do gráfico de baixo?</b> Ela vai de 100% a 105% da demanda. Acima dela "
            "há sobrecontratação, abaixo dela há subcontratação."
        ),
        criteria=(
            Criterion(
                "🏢 Distribuidora (menor custo não repassável)",
                "Parte do custo que a distribuidora absorve.",
                cost,
                _MILLIONS,
            ),
            Criterion(_CONSUMERS, "Total pago pelos consumidores.", payment, _MILLIONS),
        ),
        indicators=(
            Indicator("Custo não repassável (menor = melhor)", "Distribuidora", cost, _MILLIONS),
            Indicator("Pagamento (menor = melhor)", "Consumidores", payment, _MILLIONS),
            Indicator("Sobrecontratação", "Negativo é ganho", over, _MILLIONS),
            Indicator("Subcontratação", "Compra no PLD e penalidade", under, _MILLIONS),
        ),
        columns={
            "Custo não repassável (R$ mi)": cost,
            "Pagamento (R$ mi)": payment,
            "Sobrecontratação (R$ mi)": over,
            "Subcontratação (R$ mi)": under,
            "Não repasse contratual (R$ mi)": contract,
        },
    )


def _simulation_view(results: AnalysisResults) -> View:
    config = results.config
    risks = {name: item.distributor_risk for name, item in results.risk.items()}
    expected = {name: item.expected / MILLION for name, item in risks.items()}
    var = {name: item.value_at_risk / MILLION for name, item in risks.items()}
    cvar = {name: item.conditional_value_at_risk / MILLION for name, item in risks.items()}
    payment = {name: item.consumer_risk.expected / MILLION for name, item in results.risk.items()}
    return View(
        key=SIMULATION,
        button="Item 3 · Monte Carlo",
        title="Item 3: Simulação de Monte Carlo",
        protocol=(
            f"{config.scenario_count} cenários dos Anos 1 a {config.horizon}, iguais para as três "
            f"estratégias, com semente {config.seed}, PLD médio de {number(config.spot_mean, 0)} "
            f"e desvio de {number(config.spot_std, 0)} R$/MWh."
        ),
        guide=(
            "<b>Como interpretar:</b> cada curva coloca os cenários do mais barato ao mais caro "
            "para a distribuidora. A área destacada à direita reúne os 5% mais caros.<br>"
            "<b>VaR e CVaR:</b> o VaR é o maior custo fora dessa área, marcado na curva, e o CVaR "
            "é a média dentro dela."
        ),
        criteria=(
            Criterion("🎯 Custo esperado", "Média de todos os cenários.", expected, _MILLIONS),
            Criterion("📉 VaR 5%", "Maior custo fora dos 5% piores cenários.", var, _MILLIONS),
            Criterion("🔥 CVaR 5%", "Média dos 5% piores cenários.", cvar, _MILLIONS),
            Criterion(_CONSUMERS, "Pagamento médio dos consumidores.", payment, _MILLIONS),
        ),
        indicators=(
            Indicator("Custo esperado (menor = melhor)", "Distribuidora", expected, _MILLIONS),
            Indicator("VaR 5% (menor = melhor)", "Distribuidora", var, _MILLIONS),
            Indicator("CVaR 5% (menor = melhor)", "Distribuidora", cvar, _MILLIONS),
            Indicator("Pagamento (menor = melhor)", "Consumidores", payment, _MILLIONS),
        ),
        columns={
            "Custo esperado (R$ mi)": expected,
            "Variância (R$ mi)²": {k: v.variance / MILLION**2 for k, v in risks.items()},
            "Desvio padrão (R$ mi)": {k: v.std_dev / MILLION for k, v in risks.items()},
            "VaR 5% (R$ mi)": var,
            "CVaR 5% (R$ mi)": cvar,
            "Pagamento (R$ mi)": payment,
        },
    )
