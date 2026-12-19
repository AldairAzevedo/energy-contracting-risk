"""Conteúdo do relatório final: capa, tabelas, figuras e análises."""

from pathlib import Path
from typing import Callable, List, Mapping, Sequence

import numpy as np

from src.core.case_data import YEARS
from src.core.risk import tail_size
from src.core.settlement import YearSettlement
from src.pipelines.analysis import AnalysisResults
from src.pipelines.deterministic import PeriodSettlement
from src.pipelines.monte_carlo import StrategyRisk
from src.ui.docx_builder import ReportBuilder
from src.ui.formatting import MILLION, millions, number, thousands
from src.ui.page_art import BAND_HEIGHT_CM, cover_background, header_band
from src.ui.theme import (
    AMBER,
    BLUE,
    COVER_AUTHOR,
    COVER_COURSE,
    COVER_INSTITUTION,
    COVER_SECONDARY,
    GREEN,
    WHITE,
)

_TITLE = "Contratação de Energia de uma Distribuidora"
_AUTHOR = "Aldair da Silva Azevedo"
_HEADER_TAG = f"UFAM · PPGEE · PGENE585 | {_TITLE}"
_FOOTER_AUTHOR = f"Mestrando: {_AUTHOR}  |  Prof. Dr.: Kenny Vinente"
_DISTRIBUTOR, _CONSUMERS = "Melhor para a distribuidora", "Melhor para os consumidores"
_E1, _E2, _E3 = "Estratégia 1", "Estratégia 2", "Estratégia 3"
_STRATEGY = "Estratégia"
_YEAR_HEADER = [f"Ano {year}" for year in YEARS]
_TOTAL = "Total"
_VARIANCE_UNIT = MILLION**2


def build_report(
    results: AnalysisResults, charts: Mapping[str, Path], crest: Path, path: Path
) -> Path:
    """Monta o relatório completo em DOCX."""
    builder = ReportBuilder(_TITLE, _AUTHOR)
    _cover(builder, crest)
    builder.body_section(header_band(), BAND_HEIGHT_CM, _HEADER_TAG, _FOOTER_AUTHOR)
    builder.table_of_contents("SUMÁRIO")
    _premises(builder, results)
    _mix_section(builder, results, charts)
    _scenario_section(builder, results, charts)
    _simulation_section(builder, results, charts)
    _conclusion(builder, results)
    _appendices(builder, results)
    return builder.save(path)


def _cover(builder: ReportBuilder, crest: Path) -> None:
    builder.page_background(
        cover_background(crest), "Fundo da capa com o brasão da Universidade Federal do Amazonas"
    )
    builder.cover_line("UNIVERSIDADE FEDERAL DO AMAZONAS (UFAM)", 14, COVER_INSTITUTION, True, 150)
    builder.cover_line("Faculdade de Tecnologia (FT)", 11.5, COVER_SECONDARY)
    builder.cover_line(
        "Programa de Pós-Graduação em Engenharia Elétrica (PPGEE)", 11.5, COVER_SECONDARY
    )
    builder.cover_line(
        "PGENE585 – Transição Energética Sustentável e Mercados de Energia", 11, COVER_COURSE, True
    )
    builder.cover_line(_TITLE, 30, WHITE, True, 60)
    builder.cover_line(
        "Preço Mix, custos não repassáveis e risco (VaR e CVaR) de três estratégias de compra em "
        "leilões regulados",
        14,
        COVER_SECONDARY,
        space_before=12,
    )
    builder.cover_line(f"Mestrando: {_AUTHOR}", 13, COVER_AUTHOR, True, 90)
    builder.cover_line("Prof. Dr.: Kenny Vinente", 13, COVER_AUTHOR, True)
    builder.cover_line("Manaus - AM   ·   2026", 11, COVER_SECONDARY, space_before=8)


def _premises(builder: ReportBuilder, results: AnalysisResults) -> None:
    builder.heading("1 OBJETIVO E PREMISSAS", new_page=True)
    builder.paragraph(
        "Este relatório compara três estratégias de compra de energia de uma distribuidora que, "
        "ao final do Ano 0, tem demanda de 100 MWm e está 100% contratada. A comparação responde, "
        "em cada item, qual estratégia é melhor para a distribuidora e qual é melhor para os "
        "consumidores."
    )
    builder.paragraph("Os cálculos seguem o enunciado, com as seguintes definições:")
    negative = int((results.paths.spot < 0).sum())
    builder.bullets(
        [
            "Cada ano tem 8.760 horas. Os valores são nominais, sem desconto no tempo.",
            "Os Itens 1 e 2 cobrem os Anos 0 a 5. O Item 3 cobre os Anos 1 a 5, que são os anos "
            "com PLD e demanda sorteados.",
            "O custo não repassável é a soma de sobrecontratação, subcontratação e não repasse "
            "contratual. Valor positivo é perda da distribuidora e valor negativo é ganho.",
            "O pagamento dos consumidores é o custo total (contratos, saldo no mercado de curto "
            "prazo e penalidade) menos a parcela absorvida pela distribuidora.",
            "No leilão A-3, o volume com repasse total é de 2% da demanda de dois anos antes: "
            "1,98 MWm no leilão do Ano 0, 1,94 MWm no do Ano 1 e 2,00 MWm no do Ano 2.",
            f"Na simulação, o PLD segue a distribuição normal do enunciado sem truncamento. Dos "
            f"500 valores sorteados, {negative} é negativo. Trocá-lo por zero não altera os custos "
            "não repassáveis de nenhuma estratégia.",
        ]
    )


def _mix_section(
    builder: ReportBuilder, results: AnalysisResults, charts: Mapping[str, Path]
) -> None:
    builder.heading("2 PREÇO MIX DAS ESTRATÉGIAS")
    builder.heading("2.1 Volumes contratados e Preço Mix", level=2)
    builder.paragraph(
        "A Tabela 1 mostra o volume vigente em cada ano, somando os contratos remanescentes e as "
        "novas compras em período de entrega. A Tabela 2 e a Figura 1 apresentam o Preço Mix "
        "correspondente."
    )
    builder.table(
        "Volume contratado vigente (MWm)",
        [_STRATEGY, *_YEAR_HEADER],
        [[name, *map(number, mix.volumes)] for name, mix in results.mix.items()],
    )
    builder.table(
        "Preço Mix anual (R$/MWh)",
        [_STRATEGY, *_YEAR_HEADER, "Média", "Média pond."],
        [
            [
                name,
                *map(number, mix.prices),
                number(mix.simple_average),
                number(mix.weighted_average),
            ]
            for name, mix in results.mix.items()
        ],
        first_width_cm=2.6,
        font_size=9,
        note="Média pond.: média ponderada pelo volume contratado de cada ano.",
    )
    builder.figure(
        "Preço Mix anual por estratégia",
        charts["mix"],
        "Linhas do Preço Mix das três estratégias entre os Anos 0 e 5",
    )
    _mix_analysis(builder, results)


def _mix_analysis(builder: ReportBuilder, results: AnalysisResults) -> None:
    mix = results.mix
    builder.heading("2.2 Qual estratégia tem os preços mais vantajosos", level=2)
    builder.paragraph(
        f"A Estratégia 1 tem o menor preço médio do período: {number(mix[_E1].simple_average)} "
        f"R$/MWh na média simples, contra {number(mix[_E3].simple_average)} da Estratégia 3 e "
        f"{number(mix[_E2].simple_average)} da Estratégia 2. A ordem é a mesma na média ponderada. "
        f"A vantagem vem do Ano 5, quando o Mix da Estratégia 1 cai para "
        f"{number(mix[_E1].prices[5])} R$/MWh, porque ela comprou 18 MWm no leilão A-5 a "
        "74 R$/MWh e tem só 1,12 MWm de A-0 em entrega nesse ano."
    )
    builder.paragraph(
        "Nos Anos 2, 3 e 4 a Estratégia 3 é a mais barata. No Ano 2 ela tem mais energia do A-1 "
        "contratado a 99 R$/MWh e menos energia contratada a 103 e 107 R$/MWh. A partir do Ano 3, "
        "recebe 25 MWm do A-3 do Ano 0, a 98 R$/MWh. A diferença, porém, não passa de "
        f"{number(mix[_E1].prices[3] - mix[_E3].prices[3])} R$/MWh em um ano, enquanto no Ano 5 "
        f"a Estratégia 1 é {number(mix[_E3].prices[5] - mix[_E1].prices[5])} R$/MWh mais barata "
        "que a Estratégia 3."
    )
    builder.paragraph(
        "A Tabela 3 mostra a parcela do custo dos contratos que a distribuidora não pode repassar "
        "por causa dos limites do A-0 e do A-3. Essa parcela não depende do PLD nem da demanda."
    )
    periods = next(iter(results.settlements.values()))
    builder.table(
        "Custo de não repasse contratual (R$ mil)",
        [_STRATEGY, *_YEAR_HEADER, _TOTAL],
        _settlement_rows(periods, lambda item: item.contractual, thousands),
        first_width_cm=2.6,
    )
    builder.card(
        _CONSUMERS,
        "Estratégia 1. O Mix é a base do preço que eles pagam, e ela tem a menor média do período.",
        GREEN,
    )
    builder.card(
        _DISTRIBUTOR,
        "Estratégia 1, pelo critério de preço. Tem o menor Mix médio e o menor não repasse "
        f"contratual, de R$ {thousands(periods[_E1].contractual_total)} mil no período, contra R$ "
        f"{thousands(periods[_E3].contractual_total)} mil da Estratégia 3 e R$ "
        f"{thousands(periods[_E2].contractual_total)} mil da Estratégia 2. Esta última perde mais "
        "porque concentra compras de A-0 acima do VR, com 15 MWm a 104 R$/MWh no Ano 4.",
        BLUE,
    )
    builder.paragraph(
        "O Mix, sozinho, não define o resultado da distribuidora. O volume contratado também "
        "precisa acompanhar a demanda, e é isso que os próximos itens avaliam."
    )


def _settlement_rows(
    periods: Mapping[str, PeriodSettlement],
    getter: Callable[[YearSettlement], float],
    formatter: Callable[[float], str],
) -> List[List[str]]:
    rows = []
    for name, period in periods.items():
        values = [getter(item) for item in period.years]
        rows.append([name, *map(formatter, values), formatter(sum(values))])
    return rows


def _scenario_section(
    builder: ReportBuilder, results: AnalysisResults, charts: Mapping[str, Path]
) -> None:
    builder.heading("3 DESEMPENHO NOS CENÁRIOS 1 E 2")
    builder.paragraph(
        "A Figura 2 compara o volume contratado com a faixa de 100% a 105% da demanda. Dentro da "
        "faixa a distribuidora não tem perda de volume. Acima dela, o excedente é vendido ao PLD "
        "por sua conta. Abaixo, ela paga parte da compra de curto prazo e a penalidade."
    )
    builder.figure(
        "Volume contratado e faixa de repasse nos Cenários 1 e 2",
        charts["coverage"],
        "Volume contratado das três estratégias diante da faixa de 100% a 105% da demanda",
        width_cm=13.0,
    )
    _consumer_tables(builder, results)
    _distributor_tables(builder, results, charts)
    _scenario_analysis(builder, results)


def _consumer_tables(builder: ReportBuilder, results: AnalysisResults) -> None:
    builder.heading("3.1 Valor pago pelos consumidores", level=2)
    builder.paragraph("As Tabelas 4 e 5 mostram o pagamento dos consumidores em cada cenário.")
    for scenario, periods in results.settlements.items():
        builder.table(
            f"Pagamento dos consumidores no {scenario} (R$ milhões)",
            [_STRATEGY, *_YEAR_HEADER, _TOTAL],
            _settlement_rows(periods, lambda item: item.consumer_payment, millions),
            first_width_cm=2.6,
        )
    first, second = results.settlements.values()
    builder.paragraph(
        "Nos dois cenários os consumidores pagam menos com a Estratégia 1. No Cenário 1, a "
        f"economia é de R$ {_gap(first, _E3)} milhões em relação à Estratégia 3 e de R$ "
        f"{_gap(first, _E2)} milhões em relação à Estratégia 2. No Cenário 2, é de R$ "
        f"{_gap(second, _E2)} milhões sobre a Estratégia 2 e de R$ {_gap(second, _E3)} milhões "
        "sobre a Estratégia 3. A vantagem vem do Ano 5, quando o Mix da Estratégia 1 é o menor. "
        "Entre os Anos 2 e 4, ela é a opção mais cara para o consumidor nos dois cenários. No "
        "Cenário 1, isso já acontece no Ano 1."
    )


def _gap(periods: Mapping[str, PeriodSettlement], other: str) -> str:
    return millions(periods[other].consumer_total - periods[_E1].consumer_total)


def _distributor_tables(
    builder: ReportBuilder, results: AnalysisResults, charts: Mapping[str, Path]
) -> None:
    builder.heading("3.2 Custos não repassáveis da distribuidora", level=2)
    builder.paragraph(
        "As Tabelas 6 e 7 e a Figura 3 mostram o custo absorvido em cada ano. A Tabela 8 separa o "
        "total do período por tipo de custo."
    )
    for scenario, periods in results.settlements.items():
        builder.table(
            f"Custos não repassáveis no {scenario} (R$ mil)",
            [_STRATEGY, *_YEAR_HEADER, _TOTAL],
            _settlement_rows(periods, lambda item: item.distributor_cost, thousands),
            first_width_cm=2.6,
            note="Valores negativos são ganhos.",
        )
    builder.figure(
        "Custos não repassáveis por ano nos Cenários 1 e 2",
        charts["distributor"],
        "Colunas com os custos não repassáveis anuais por estratégia em cada cenário",
    )
    builder.table(
        "Composição dos custos não repassáveis no período (R$ mil)",
        [
            "Cenário e estratégia",
            "Sobrecontratação",
            "Subcontratação",
            "Não repasse contratual",
            _TOTAL,
        ],
        [
            [
                f"{scenario}, {_short(name)}",
                thousands(period.overcontracting_total),
                thousands(period.undercontracting_total),
                thousands(period.contractual_total),
                thousands(period.distributor_total),
            ]
            for scenario, periods in results.settlements.items()
            for name, period in periods.items()
        ],
        first_width_cm=3.4,
        font_size=9,
        note="E1, E2 e E3 são as Estratégias 1, 2 e 3.",
    )


def _short(name: str) -> str:
    return f"E{name[-1]}"


def _scenario_analysis(builder: ReportBuilder, results: AnalysisResults) -> None:
    first, second = results.settlements.values()
    builder.heading("3.3 Análise comparativa", level=2)
    builder.paragraph(
        f"No Cenário 1, a Estratégia 3 tem o menor custo para a distribuidora, R$ "
        f"{thousands(first[_E3].distributor_total)} mil, seguida de perto pela Estratégia 1, com "
        f"R$ {thousands(first[_E1].distributor_total)} mil. As duas erram em pontos diferentes. "
        "A Estratégia 3 fica 0,78 MWm abaixo da demanda no Ano 1 e gasta R$ "
        f"{thousands(first[_E3].undercontracting_total)} mil com essa falta. A Estratégia 1 fica "
        f"0,55 MWm abaixo no Ano 4, com custo de R$ {thousands(first[_E1].undercontracting_total)} "
        "mil. A Estratégia 2 nunca fica subcontratada, mas é a mais cara por causa do não repasse "
        "contratual."
    )
    builder.paragraph(
        "No Cenário 2 a demanda cresce menos e todas as estratégias ficam sobrecontratadas em "
        "algum momento. O Ano 2 é o pior para as três, porque o PLD de 78,90 R$/MWh está bem "
        "abaixo do Mix. Nos anos seguintes o PLD supera o Mix e o excedente passa a gerar ganho. "
        "Como a Estratégia 3 é a que mais sobra, com 126 a 127 MWm a partir do Ano 3, é ela que "
        f"mais ganha: termina o período com resultado favorável de R$ "
        f"{thousands(-second[_E3].distributor_total)} mil, enquanto as Estratégias 1 e 2 perdem "
        f"R$ {thousands(second[_E1].distributor_total)} mil e R$ "
        f"{thousands(second[_E2].distributor_total)} mil."
    )
    builder.card(
        _DISTRIBUTOR,
        "Estratégia 3, nos dois cenários. O resultado depende de vender o excedente a um PLD maior "
        "que o Mix nos últimos anos, o que não é garantido.",
        BLUE,
    )
    builder.card(
        _CONSUMERS,
        "Estratégia 1, nos dois cenários, pelo menor pagamento total. A Estratégia 2 não é a "
        "melhor para nenhum dos dois lados.",
        GREEN,
    )


def _simulation_section(
    builder: ReportBuilder, results: AnalysisResults, charts: Mapping[str, Path]
) -> None:
    builder.heading("4 SIMULAÇÃO COM 100 CENÁRIOS")
    builder.heading("4.1 Estatísticas e medidas de risco", level=2)
    builder.paragraph(
        "Foram sorteados 100 cenários de PLD e demanda para os Anos 1 a 5, com semente fixa, e os "
        "mesmos cenários foram aplicados às três estratégias. A Tabela 9 resume o custo não "
        "repassável acumulado nos cinco anos. O VaR de 5% é o custo na 95ª posição da ordem "
        "crescente e o CVaR de 5% é a média dos cinco maiores custos."
    )
    builder.table(
        "Custo não repassável nos 100 cenários (R$ milhões)",
        ["Medida", *results.strategies],
        _risk_rows(list(results.risk.values())),
        first_width_cm=6.4,
        note="Variância populacional, com os 100 cenários equiprováveis.",
    )
    builder.paragraph(
        "Na Figura 4, a área sombreada marca os cinco piores cenários. A Figura 5 sobrepõe as três "
        "curvas, e o marcador sobre cada uma indica o VaR da estratégia."
    )
    builder.figure(
        "Custos não repassados em ordem crescente, com VaR e CVaR de 5%",
        charts["ordered"],
        "Três painéis com os 100 custos ordenados de cada estratégia e as linhas de VaR e CVaR",
        width_cm=15.0,
    )
    builder.figure(
        "Comparação das curvas de custo ordenado",
        charts["comparison"],
        "Curvas de custo ordenado das três estratégias no mesmo eixo, com o VaR destacado",
        width_cm=15.0,
    )
    _risk_origin(builder, results)
    _simulation_analysis(builder, results)


def _risk_rows(risks: Sequence[StrategyRisk]) -> List[List[str]]:
    summaries = [risk.distributor_risk for risk in risks]
    return [
        ["Valor esperado", *(millions(item.expected) for item in summaries)],
        ["Variância (R$ milhões)²", *(number(i.variance / _VARIANCE_UNIT) for i in summaries)],
        ["Desvio padrão", *(millions(item.std_dev) for item in summaries)],
        ["VaR 5%", *(millions(item.value_at_risk) for item in summaries)],
        ["CVaR 5%", *(millions(item.conditional_value_at_risk) for item in summaries)],
        ["Menor custo", *(millions(item.minimum) for item in summaries)],
        ["Maior custo", *(millions(item.maximum) for item in summaries)],
        [
            "Cenários com ganho (de 100)",
            *(str(int((risk.distributor_costs < 0).sum())) for risk in risks),
        ],
    ]


def _tail_mean(risk: StrategyRisk, component: np.ndarray, tail: int) -> float:
    worst = np.argsort(risk.distributor_costs)[-tail:]
    return float(component[worst].mean())


def _risk_origin(builder: ReportBuilder, results: AnalysisResults) -> None:
    tail = tail_size(results.config.scenario_count, results.config.tail_probability)
    builder.heading("4.2 Origem dos custos", level=2)
    builder.paragraph("A Tabela 10 separa o custo médio e o custo dos piores cenários por tipo.")
    header = [
        "Parcela",
        *(f"{name} {kind}" for name in ("E1", "E2", "E3") for kind in ("média", "cauda")),
    ]
    labels = (
        ("Sobrecontratação", "overcontracting"),
        ("Subcontratação", "undercontracting"),
        ("Não repasse contratual", "contractual"),
        (_TOTAL, "distributor_costs"),
    )
    rows = []
    for label, attribute in labels:
        row = [label]
        for risk in results.risk.values():
            values = getattr(risk, attribute)
            row += [millions(float(values.mean())), millions(_tail_mean(risk, values, tail))]
        rows.append(row)
    builder.table(
        "Composição do custo médio e do custo nos cinco piores cenários (R$ milhões)",
        header,
        rows,
        first_width_cm=4.3,
        note="E1, E2 e E3 são as Estratégias 1, 2 e 3. Cauda: média dos cinco piores cenários.",
    )
    builder.paragraph(
        "Cada estratégia perde dinheiro por um motivo. Na Estratégia 1 o problema é a falta de "
        f"energia: ela fica abaixo da demanda em {_shortages(results, _E1, 4)} cenários no Ano 4 "
        f"e em {_shortages(results, _E1, 5)} no Ano 5, e a subcontratação domina os piores "
        "casos. Na Estratégia 2 o custo médio é quase todo de não repasse contratual, que é certo "
        "e conhecido de antemão, e os piores casos vêm da sobra vendida a PLD baixo. Na Estratégia "
        "3 a sobrecontratação quase se anula na média, mas "
        "domina os piores cenários, quando o PLD fica baixo nos anos de maior sobra. Ela também "
        f"fica subcontratada no Ano 1 em {_shortages(results, _E3, 1)} dos 100 cenários."
    )


def _shortages(results: AnalysisResults, name: str, year: int) -> int:
    volume = results.mix[name].volumes[year]
    return int((results.paths.demand[:, year - 1] > volume).sum())


def break_even_tail_weight(results: AnalysisResults) -> float:
    """Peso do CVaR que iguala as Estratégias 2 e 3 na média ponderada entre esperado e CVaR."""
    averse = results.risk[_E2].distributor_risk
    neutral = results.risk[_E3].distributor_risk
    saving = averse.expected - neutral.expected
    tail_increase = neutral.conditional_value_at_risk - averse.conditional_value_at_risk
    return saving / (saving + tail_increase)


def _simulation_analysis(builder: ReportBuilder, results: AnalysisResults) -> None:
    risk = {name: item.distributor_risk for name, item in results.risk.items()}
    consumer = {name: item.consumer_risk for name, item in results.risk.items()}
    builder.heading("4.3 Análise comparativa", level=2)
    builder.card(
        "Melhor para a distribuidora pelo custo esperado",
        f"Estratégia 3, com R$ {millions(risk[_E3].expected)} milhões, contra R$ "
        f"{millions(risk[_E2].expected)} milhões da Estratégia 2 e R$ "
        f"{millions(risk[_E1].expected)} milhões da Estratégia 1. Ela também é a mais arriscada, "
        "com a maior variância, o maior VaR e o maior CVaR.",
        BLUE,
    )
    tail_gap = risk[_E3].conditional_value_at_risk - risk[_E2].conditional_value_at_risk
    builder.card(
        "Melhor para a distribuidora pelo risco",
        "Estratégia 2, com o menor VaR e o menor CVaR. O CVaR de R$ "
        f"{millions(risk[_E2].conditional_value_at_risk)} milhões fica R$ {millions(tail_gap)} "
        "milhões abaixo do da Estratégia 3, em troca de um custo médio R$ "
        f"{millions(risk[_E2].expected - risk[_E3].expected)} milhão maior.",
        AMBER,
    )
    builder.paragraph(
        "A escolha depende do peso que a distribuidora dá às perdas extremas. Em uma média "
        "ponderada entre valor esperado e CVaR, a Estratégia 2 passa a ser preferida à Estratégia "
        f"3 quando o peso do CVaR supera cerca de "
        f"{number(100 * break_even_tail_weight(results), 0)}%. A Estratégia 1 tem custo esperado "
        "praticamente igual ao da Estratégia 2, com VaR e CVaR maiores, e por isso não é a escolha "
        "da distribuidora em nenhum dos dois critérios."
    )
    builder.paragraph("A Tabela 11 traz o pagamento dos consumidores nos mesmos cenários.")
    builder.table(
        "Pagamento dos consumidores nos 100 cenários (R$ milhões)",
        ["Medida", *results.strategies],
        [
            ["Valor esperado", *(millions(item.expected) for item in consumer.values())],
            ["Desvio padrão", *(millions(item.std_dev) for item in consumer.values())],
            [
                "Média dos cinco maiores",
                *(millions(item.conditional_value_at_risk) for item in consumer.values()),
            ],
        ],
        first_width_cm=6.4,
    )
    best = consumer[_E1].expected
    builder.card(
        _CONSUMERS,
        "Estratégia 1. Tem o menor pagamento esperado, R$ "
        f"{millions(consumer[_E3].expected - best)} milhão abaixo da Estratégia 3 e R$ "
        f"{millions(consumer[_E2].expected - best)} milhões abaixo da Estratégia 2, e também o "
        "menor valor nos piores casos.",
        GREEN,
    )
    seeds = results.robustness_seeds
    counts = results.robustness
    builder.paragraph(
        "Como 100 cenários são uma amostra pequena, a simulação foi repetida com outras "
        f"{seeds} sementes. A Estratégia 3 teve o menor custo esperado em "
        f"{counts['expected'][_E3]} repetições, a Estratégia 2 teve o menor CVaR em "
        f"{counts['cvar'][_E2]} e a Estratégia 1 teve o menor pagamento esperado dos consumidores "
        f"em {counts['consumer'][_E1]}. As conclusões se mantêm na "
        "grande maioria dos sorteios."
    )


def _conclusion(builder: ReportBuilder, results: AnalysisResults) -> None:
    builder.heading("5 CONCLUSÃO")
    builder.paragraph(
        "A Tabela 12 reúne a melhor estratégia em cada item. Nenhuma é a melhor para os dois lados "
        "nos três itens."
    )
    builder.table(
        "Melhor estratégia por item e por interessado",
        ["Item", "Distribuidora", "Consumidores"],
        [
            ["1. Preço Mix", _E1, _E1],
            ["2. Cenário 1", _E3, _E1],
            ["2. Cenário 2", _E3, _E1],
            ["3. Valor esperado", _E3, _E1],
            ["3. VaR e CVaR", _E2, _E1],
        ],
        first_width_cm=5.0,
        note="Consumidores no Item 3: pagamento esperado e dos piores casos.",
    )
    builder.card(
        "Consumidores",
        "A Estratégia 1 é a melhor em todos os itens. O Preço Mix mais baixo do Ano 5, formado "
        "pela compra no leilão A-5, compensa os anos intermediários mais caros. Para a "
        "distribuidora, porém, a folga pequena a partir do Ano 4 traz risco de subcontratação.",
        GREEN,
    )
    builder.card(
        "Distribuidora",
        "A recomendação é a Estratégia 3. Ela tem o menor custo nos Cenários 1 e 2 e o menor custo "
        "esperado na simulação, resultado que se repetiu em "
        f"{results.robustness['expected'][_E3]} das {results.robustness_seeds} repetições. Em "
        "troca, a empresa aceita um risco maior, porque depende de vender ao PLD uma sobra bem "
        "acima dos 105% da demanda. Se a prioridade for limitar as perdas extremas, a alternativa "
        "é a Estratégia 2, que tem o menor VaR e o menor CVaR.",
        BLUE,
    )


def _appendices(builder: ReportBuilder, results: AnalysisResults) -> None:
    builder.heading("APÊNDICE A – CUSTO NÃO REPASSADO EM CADA CENÁRIO", new_page=True)
    costs = [risk.distributor_costs for risk in results.risk.values()]
    half = results.config.scenario_count // 2
    rows = []
    for index in range(half):
        row: List[str] = []
        for scenario in (index, index + half):
            row += [str(scenario + 1), *(thousands(float(values[scenario])) for values in costs)]
        rows.append(row)
    builder.table(
        "Custo não repassado por cenário sorteado, Anos 1 a 5 (R$ mil)",
        ["Cenário", "E1", "E2", "E3"] * 2,
        rows,
        first_width_cm=2.0,
        font_size=7.5,
        note="Valores negativos são ganhos.",
        keep_together=False,
    )
    builder.heading("APÊNDICE B – CENÁRIOS SORTEADOS DE PLD E DEMANDA", new_page=True)
    years = range(1, results.config.horizon + 1)
    builder.table(
        "PLD (R$/MWh) e demanda (MWm) dos 100 cenários",
        ["Cenário", *(f"PLD {year}" for year in years), *(f"D {year}" for year in years)],
        [
            [str(index), *map(number, spot), *(number(value, 1) for value in demand)]
            for index, (spot, demand) in enumerate(
                zip(results.paths.spot, results.paths.demand), start=1
            )
        ],
        first_width_cm=1.8,
        font_size=8,
        note="PLD t e D t são os valores do Ano t.",
        keep_together=False,
    )
