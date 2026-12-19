"""Gerador oficial de slides UFAM/PPGEE (PPTX + PDF) do trabalho de contratação de energia."""

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, Mapping, Sequence, Tuple

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.core.case_data import STRATEGY_VOLUMES, YEARS  # noqa: E402
from src.pipelines.analysis import AnalysisResults, run_analysis  # noqa: E402
from src.pipelines.deterministic import PeriodSettlement  # noqa: E402
from src.pipelines.monte_carlo import SimulationConfig  # noqa: E402
from src.ui import theme  # noqa: E402
from src.ui.charts import generate_slide_charts  # noqa: E402
from src.ui.formatting import millions, number, thousands  # noqa: E402
from src.ui.report import break_even_tail_weight  # noqa: E402

Cards = Sequence[Tuple[str, str]]
Rows = List[List[str]]

_E1, _E2, _E3 = STRATEGY_VOLUMES
_TOTAL_SLIDES = 18
_AUTHOR = "Aldair da Silva Azevedo"
_HEADER_TAG = "UFAM · PPGEE · PGENE585 | Contratação de Energia de uma Distribuidora"
_FOOTER_AUTHOR = f"Mestrando: {_AUTHOR}  |  Docente: Prof. Dr. Kenny Vinente"
_CREST_TEXT = "Brasão da UFAM"
_STRATEGY_HEADER = "Estratégia"
_CONSUMERS = "Consumidores: "
_DISTRIBUTOR = "Distribuidora: "
_ACCENTS = (theme.BLUE, theme.GREEN, theme.AMBER, theme.NAVY)
_POWERPOINT_PDF_FORMAT = 32


@dataclass(frozen=True)
class Area:
    """Retângulo do slide, em polegadas."""

    left: float
    top: float
    width: float
    height: float

    def inches(self) -> Tuple[int, ...]:
        """Posição e tamanho na unidade do PowerPoint."""
        return tuple(Inches(value) for value in (self.left, self.top, self.width, self.height))


_PAGE = Area(0, 0, 13.333, 7.5)
_BODY = Area(0.6, 1.65, 12.133, 5.2)
_CHART_BODY = Area(0.6, 1.65, 7.9, 5.2)
_CHART_CARDS = Area(8.7, 1.65, 4.033, 5.2)


@dataclass(frozen=True)
class SlideText:
    """Textos de um slide de conteúdo."""

    title: str
    subtitle: str
    cards: Cards
    notes: str


@dataclass(frozen=True)
class TableSpec:
    """Tabela de resultados; `best` marca as células (linha, coluna) em destaque."""

    rows: Rows
    widths: Sequence[float]
    best: Sequence[Tuple[int, int]] = ()


def _color(value: str) -> RGBColor:
    return RGBColor.from_string(value.lstrip("#"))


def _style(font: Any, size: float, color: str, bold: bool = False) -> None:
    font.size = Pt(size)
    font.bold = bold
    font.color.rgb = _color(color)


class SlideDeck:
    """Apresentação 16:9 com a identidade visual da UFAM/PPGEE."""

    def __init__(self, crest: Path) -> None:
        self._presentation = Presentation()
        self._presentation.slide_width = Inches(_PAGE.width)
        self._presentation.slide_height = Inches(_PAGE.height)
        properties = self._presentation.core_properties
        properties.author = properties.last_modified_by = _AUTHOR
        properties.title = "Contratação de Energia de uma Distribuidora (PGENE585)"
        self._crest = str(crest)

    def save(self, path: Path) -> Path:
        """Grava o PPTX, conferindo a numeração dos slides."""
        if len(self._presentation.slides) != _TOTAL_SLIDES:
            raise ValueError("A quantidade de slides não confere com a numeração.")
        self._presentation.save(str(path))
        return path

    def cover(self, title: str, subtitle: str, notes: str) -> None:
        """Capa institucional."""
        slide = self._new_slide(notes)
        self._block(slide, _PAGE, theme.NAVY)
        self._block(slide, Area(0, 0, 0.28, _PAGE.height), theme.GREEN)
        self._block(slide, Area(0.28, 0, 0.08, _PAGE.height), theme.AMBER)
        badge = self._block(
            slide, Area(10.65, 0.95, 2.0, 2.05), theme.WHITE, MSO_SHAPE.ROUNDED_RECTANGLE
        )
        badge.line.color.rgb = _color(theme.AMBER)
        badge.line.width = Pt(2)
        self._picture(slide, self._crest, Area(10.83, 1.12, 1.64, 1.7), _CREST_TEXT)

        institution = "UNIVERSIDADE FEDERAL DO AMAZONAS (UFAM)"
        program = (
            "Faculdade de Tecnologia (FT) · Programa de Pós-Graduação em Engenharia Elétrica "
            "(PPGEE)"
        )
        course = "PGENE585 — Transição Energética Sustentável e Mercados de Energia"
        left, width = 0.95, 9.4
        self._text(
            slide, Area(left, 1.1, width, 0.36), institution, 15, theme.COVER_INSTITUTION, True
        )
        self._text(slide, Area(left, 1.48, width, 0.34), program, 13, theme.COVER_SECONDARY)
        self._text(slide, Area(left, 1.84, width, 0.34), course, 12, theme.COVER_COURSE, True)
        self._title(slide, Area(left, 2.75, width, 1.35), title, 34, theme.WHITE)
        self._text(slide, Area(left, 4.2, width, 0.8), subtitle, 16, theme.COVER_SECONDARY)
        self._text(slide, Area(left, 5.6, width, 0.4), _FOOTER_AUTHOR, 14, theme.COVER_AUTHOR, True)
        self._text(
            slide, Area(left, 6.0, width, 0.4), "Manaus - AM   ·   2026", 12, theme.COVER_SECONDARY
        )

    def text_slide(self, text: SlideText) -> None:
        """Slide só com cartões."""
        self._cards(self._content_slide(text), text.cards, _BODY)

    def table_slide(self, text: SlideText, table: TableSpec) -> None:
        """Tabela de resultados com a leitura em cartões logo abaixo."""
        slide = self._content_slide(text)
        height = 0.44 * len(table.rows)
        area = Area(_BODY.left, _BODY.top, _BODY.width, height)
        grid = slide.shapes.add_table(len(table.rows), len(table.rows[0]), *area.inches()).table
        for column, width in zip(grid.columns, table.widths):
            column.width = Inches(width)
        for row_index, row in enumerate(table.rows):
            for column_index, value in enumerate(row):
                position = (row_index, column_index)
                self._cell(grid.cell(*position), value, position, position in table.best)
        used = height + 0.25
        self._cards(
            slide,
            text.cards,
            Area(_BODY.left, _BODY.top + used, _BODY.width, _BODY.height - used),
        )

    def chart_slide(self, text: SlideText, image: Path) -> None:
        """Gráfico à esquerda e a leitura dele à direita."""
        slide = self._content_slide(text)
        self._picture(slide, str(image), _CHART_BODY, f"Gráfico: {text.subtitle}")
        self._cards(slide, text.cards, _CHART_CARDS)

    def _new_slide(self, notes: str) -> Any:
        title_only = self._presentation.slide_layouts[5]
        slide = self._presentation.slides.add_slide(title_only)
        slide.notes_slide.notes_text_frame.text = notes
        return slide

    def _content_slide(self, text: SlideText) -> Any:
        slide = self._new_slide(text.notes)
        self._title(slide, Area(0.6, 0.55, 11.3, 0.5), text.title, 24, theme.NAVY)
        self._text(slide, Area(0.6, 1.07, 11.3, 0.36), text.subtitle, 13, theme.BLUE)
        self._block(slide, Area(0, 0, _PAGE.width, 0.36), theme.NAVY)
        self._text(slide, Area(0.6, 0.08, 11.3, 0.24), _HEADER_TAG, 10, theme.HEADER_TEXT, True)
        self._block(slide, Area(0, 0.36, _PAGE.width, 0.04), theme.GREEN)
        self._block(slide, Area(_BODY.left, 7.05, _BODY.width, 0.015), theme.BORDER)
        self._text(slide, Area(0.6, 7.13, 9.5, 0.24), _FOOTER_AUTHOR, 10, theme.MUTED)
        position = f"Slide {len(self._presentation.slides)} / {_TOTAL_SLIDES}"
        counter = self._text(slide, Area(10.5, 7.13, 2.233, 0.24), position, 10, theme.NAVY, True)
        counter.alignment = PP_ALIGN.RIGHT
        self._picture(slide, self._crest, Area(12.0, 0.55, 0.733, 0.85), _CREST_TEXT)
        return slide

    @staticmethod
    def _block(slide: Any, area: Area, color: str, shape: Any = MSO_SHAPE.RECTANGLE) -> Any:
        block = slide.shapes.add_shape(shape, *area.inches())
        block.fill.solid()
        block.fill.fore_color.rgb = _color(color)
        block.line.fill.background()
        block.shadow.inherit = False
        return block

    @staticmethod
    def _write(frame: Any, text: str, size: float, color: str, bold: bool) -> Any:
        frame.word_wrap = True
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        paragraph = frame.paragraphs[0]
        run = paragraph.add_run()
        run.text = text
        _style(run.font, size, color, bold)
        return paragraph

    def _text(
        self, slide: Any, area: Area, text: str, size: float, color: str, bold: bool = False
    ) -> Any:
        frame = slide.shapes.add_textbox(*area.inches()).text_frame
        return self._write(frame, text, size, color, bold)

    def _title(self, slide: Any, area: Area, text: str, size: float, color: str) -> None:
        """Usa o título nativo, que alimenta a lista de tópicos do PowerPoint."""
        title = slide.shapes.title
        title.left, title.top, title.width, title.height = area.inches()
        title._element.getparent().append(title._element)
        title.text_frame.vertical_anchor = MSO_ANCHOR.TOP
        self._write(title.text_frame, text, size, color, True).alignment = PP_ALIGN.LEFT

    @staticmethod
    def _picture(slide: Any, path: str, area: Area, description: str) -> None:
        """Encaixa a imagem na área, centralizada e sem distorcer."""
        left, top, width, height = area.inches()
        picture = slide.shapes.add_picture(path, left, top)
        scale = min(width / picture.width, height / picture.height)
        picture.width, picture.height = int(picture.width * scale), int(picture.height * scale)
        picture.left = left + (width - picture.width) // 2
        picture.top = top + (height - picture.height) // 2
        picture._element.nvPicPr.cNvPr.set("descr", description)

    @staticmethod
    def _cell(cell: Any, value: str, position: Tuple[int, int], best: bool) -> None:
        row, column = position
        background = theme.LIGHT_BACKGROUND if row % 2 == 0 else theme.WHITE
        ink = theme.GREEN if best else theme.DARK
        if row == 0:
            background, ink = theme.NAVY, theme.WHITE
        cell.fill.solid()
        cell.fill.fore_color.rgb = _color(background)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.alignment = PP_ALIGN.CENTER if column else PP_ALIGN.LEFT
        run = paragraph.add_run()
        run.text = value
        _style(run.font, 14, ink, best or row == 0)

    def _cards(self, slide: Any, cards: Cards, area: Area) -> None:
        gap = 0.16
        height = min(1.63, (area.height - gap * (len(cards) - 1)) / len(cards))
        size = 18 if area.width == _BODY.width else 15
        for index, (head, body) in enumerate(cards):
            top = area.top + index * (height + gap)
            card = self._block(
                slide, Area(area.left, top, area.width, height), theme.LIGHT_BACKGROUND
            )
            card.line.color.rgb = _color(theme.BORDER)
            card.line.width = Pt(1)
            accent = _ACCENTS[index % len(_ACCENTS)]
            self._block(slide, Area(area.left, top, 0.1, height), accent)
            text_area = Area(area.left + 0.28, top + 0.06, area.width - 0.45, height - 0.12)
            frame = slide.shapes.add_textbox(*text_area.inches()).text_frame
            frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            run = self._write(frame, head, size, theme.NAVY, True).add_run()
            run.text = body
            _style(run.font, size, theme.DARK)


def _best(values: Mapping[str, float]) -> int:
    """Linha (ou coluna) da tabela, depois do cabeçalho, com o menor valor."""
    return 1 + list(values).index(min(values, key=lambda name: values[name]))


def _introduction(deck: SlideDeck) -> None:
    deck.cover(
        "Contratação de Energia de uma Distribuidora e Gerenciamento de Riscos",
        "Três estratégias de compra nos leilões regulados, avaliadas por Preço Mix, custos não "
        "repassáveis e simulação de Monte Carlo com VaR e CVaR",
        "Apresentar o trabalho da disciplina PGENE585: comparar três estratégias de contratação "
        "e indicar a melhor para a distribuidora e para os consumidores.",
    )
    deck.text_slide(
        SlideText(
            "1. O Problema na Prática: Quanta Energia Contratar?",
            "A distribuidora compra hoje a energia que os consumidores vão usar nos próximos anos",
            (
                (
                    "O Desafio: ",
                    "No Ano 0 a distribuidora atende 100 MWm e está 100% contratada. Os contratos "
                    "antigos caem para 15 MWm no Ano 5, e é preciso repor essa energia em leilões.",
                ),
                (
                    "A Incerteza: ",
                    "A compra é feita antes de conhecer a demanda e o preço de curto prazo (PLD) "
                    "dos anos seguintes.",
                ),
                (
                    "A Pergunta: ",
                    "Entre três estratégias de compra, qual é a melhor para a distribuidora e qual "
                    "é a melhor para os consumidores?",
                ),
            ),
            "Explicar que a decisão é tomada com anos de antecedência e que errar para mais ou "
            "para menos tem custo.",
        )
    )
    deck.table_slide(
        SlideText(
            "2. Leilões Regulados: Onde a Energia É Comprada",
            "Quatro leilões, com prazos de entrega e limites de repasse ao consumidor diferentes",
            (
                (
                    "Valor de Referência (VR): ",
                    "100 R$/MWh. É o teto de repasse do A-0 e da parte do A-3 que passa de 2% da "
                    "demanda de dois anos antes do leilão.",
                ),
                (
                    "Compra Antecipada: ",
                    "No Ano 0, o A-5 custa 74 R$/MWh, contra 98 do A-3, 107 do A-1 e 113 do A-0. "
                    "Em troca, é preciso decidir cinco anos antes da entrega.",
                ),
            ),
            "Mostrar que cada leilão troca prazo por preço e que o A-0 e parte do A-3 podem "
            "deixar custo com a distribuidora.",
        ),
        TableSpec(
            [
                ["Leilão", "Início da entrega", "Duração", "Repasse ao consumidor"],
                ["A-0", "No mesmo ano", "2 anos", "Até o VR"],
                ["A-1", "1 ano depois", "4 anos", "Total"],
                ["A-3", "3 anos depois", "15 anos", "Total até 2% da demanda; acima, até o VR"],
                ["A-5", "5 anos depois", "30 anos", "Total"],
            ],
            (1.8, 2.8, 2.2, 5.333),
        ),
    )
    deck.text_slide(
        SlideText(
            "3. Custos Não Repassáveis: Onde a Distribuidora Perde",
            "Contratos entre 100% e 105% da demanda são repassados. Fora da faixa, o risco é da "
            "distribuidora",
            (
                (
                    "Sobrecontratação (acima de 105%): ",
                    "O excedente é comprado ao Preço Mix e vendido ao PLD. Pode dar ganho ou "
                    "perda, conforme o PLD do ano.",
                ),
                (
                    "Subcontratação (abaixo de 100%): ",
                    "A energia que falta é comprada ao PLD e ainda paga penalidade. É sempre perda "
                    "para a distribuidora.",
                ),
                (
                    "Não Repasse Contratual: ",
                    "É a parte do preço do A-0 e do A-3 acima do limite de repasse. Não depende do "
                    "PLD nem da demanda futura, e por isso já é conhecida no momento da compra.",
                ),
            ),
            "Deixar claro que valor positivo é perda e valor negativo é ganho em todos os slides "
            "seguintes.",
        )
    )


def _strategies(deck: SlideDeck, results: AnalysisResults) -> None:
    rows = [[_STRATEGY_HEADER, "A-0", "A-1", "A-3", "A-5", "Contratado no Ano 5"]]
    for name, purchases in STRATEGY_VOLUMES.items():
        volumes = [number(sum(values)) for values in purchases.values()]
        rows.append([name, *volumes, number(results.mix[name].volumes[-1])])
    deck.table_slide(
        SlideText(
            "4. As 3 Estratégias: Quanto Cada Uma Compra",
            "Soma dos volumes comprados por leilão nos Anos 0 a 5 e volume vigente no Ano 5 (MWm)",
            (
                (f"{_E1}: ", "Tem as maiores compras no A-1 e no A-5 e a menor no A-0."),
                (
                    f"{_E2}: ",
                    "Tem a maior compra no A-0, que custa mais que o VR em quatro dos seis anos.",
                ),
                (
                    f"{_E3}: ",
                    "Tem a maior compra no A-3 e o maior volume contratado a partir do Ano 3.",
                ),
            ),
            "Destacar o perfil de cada estratégia, que explica os resultados dos três itens.",
        ),
        TableSpec(rows, (3.133, 1.6, 1.6, 1.6, 1.6, 2.6)),
    )


def _item_1(deck: SlideDeck, results: AnalysisResults, charts: Mapping[str, Path]) -> None:
    mix = results.mix
    # O não repasse contratual não depende do cenário
    any_scenario = next(iter(results.settlements.values()))
    blocked = {name: item.contractual_total for name, item in any_scenario.items()}
    average = {name: item.simple_average for name, item in mix.items()}
    years = [f"Ano {year}" for year in YEARS]
    rows = [[_STRATEGY_HEADER, *years, "Média", "Não repasse (R$ mil)"]]
    for name, item in mix.items():
        prices = [number(price) for price in item.prices]
        rows.append([name, *prices, number(average[name]), thousands(blocked[name])])
    deck.table_slide(
        SlideText(
            f"5. Item 1 · Preço Mix: A {_E1} É a Mais Barata",
            "Preço médio dos contratos vigentes em cada ano (R$/MWh) e custo de não repasse "
            "contratual",
            (
                (
                    "Melhor para os Consumidores: ",
                    f"{_E1}. O Mix é a base do preço que eles pagam, e ela tem a menor média do "
                    f"período, {number(average[_E1])} R$/MWh.",
                ),
                (
                    "Melhor para a Distribuidora: ",
                    f"{_E1}, pelo critério de preço. Tem o menor Mix médio e o menor não repasse "
                    f"contratual, R$ {thousands(blocked[_E1])} mil.",
                ),
            ),
            "Lembrar que o Mix sozinho não define o resultado da distribuidora: o volume também "
            "precisa acompanhar a demanda.",
        ),
        TableSpec(
            rows,
            (1.933, 1.1, 1.1, 1.1, 1.1, 1.1, 1.1, 1.2, 2.4),
            ((_best(average), 7), (_best(blocked), 8)),
        ),
    )
    advantages = [first - third for first, third in zip(mix[_E1].prices, mix[_E3].prices)]
    deck.chart_slide(
        SlideText(
            "6. Item 1 · O Ano 5 Decide o Preço Mix",
            "Preço Mix anual por estratégia, Anos 0 a 5",
            (
                (
                    "Anos 2 a 4: ",
                    f"A {_E3} é a mais barata, com diferença de até "
                    f"{number(max(advantages))} R$/MWh sobre a {_E1}.",
                ),
                (
                    "Ano 5: ",
                    f"O Mix da {_E1} cai para {number(mix[_E1].prices[-1])} R$/MWh, com 18 MWm "
                    "comprados no A-5 a 74 R$/MWh.",
                ),
                (
                    "Saldo: ",
                    f"No Ano 5 a {_E1} fica {number(-advantages[-1])} R$/MWh abaixo da {_E3} e "
                    "compensa os anos anteriores.",
                ),
            ),
            "Apontar a separação das curvas no Ano 5 e ligar a queda à compra no leilão A-5.",
        ),
        charts["mix"],
    )


def _scenario_table(settlements: Mapping[str, PeriodSettlement]) -> TableSpec:
    rows = [
        [
            _STRATEGY_HEADER,
            "Consumidores (R$ mi)",
            "Sobrecontr. (R$ mil)",
            "Subcontr. (R$ mil)",
            "Não repasse (R$ mil)",
            "Custo total (R$ mil)",
        ]
    ]
    for name, item in settlements.items():
        costs = (
            item.overcontracting_total,
            item.undercontracting_total,
            item.contractual_total,
            item.distributor_total,
        )
        rows.append([name, millions(item.consumer_total), *(thousands(cost) for cost in costs)])
    payments = {name: item.consumer_total for name, item in settlements.items()}
    totals = {name: item.distributor_total for name, item in settlements.items()}
    best = ((_best(payments), 1), (_best(totals), 5))
    return TableSpec(rows, (1.933, 2.1, 2.0, 2.0, 2.1, 2.0), best)


def _item_2(deck: SlideDeck, results: AnalysisResults, charts: Mapping[str, Path]) -> None:
    first, second = results.settlements
    first_costs = {
        name: item.distributor_total for name, item in results.settlements[first].items()
    }
    gain = -results.settlements[second][_E3].distributor_total
    final_volumes = results.mix[_E3].volumes[3:]
    deck.chart_slide(
        SlideText(
            "7. Item 2 · Volume Contratado e Faixa de Repasse",
            "Volume de cada estratégia diante da faixa de 100% a 105% da demanda, Cenários 1 e 2",
            (
                (
                    f"{first}: ",
                    f"As três passam de 105% no Ano 2. No Ano 5, só a {_E3} continua acima da "
                    "faixa.",
                ),
                (
                    f"{second}: ",
                    "A demanda cresce menos, e a sobra de energia aumenta nas três estratégias.",
                ),
                (
                    "Maior Sobra: ",
                    f"A {_E3} mantém de {number(min(final_volumes), 0)} a "
                    f"{number(max(final_volumes), 0)} MWm contratados a partir do Ano 3.",
                ),
            ),
            "A área sombreada é a faixa sem perda de volume. Acima dela há excedente, abaixo há "
            "falta de energia.",
        ),
        charts["coverage"],
    )
    deck.table_slide(
        SlideText(
            f"8. Item 2 · {first}: Disputa Apertada na Distribuidora",
            "Pagamento dos consumidores e custos não repassáveis no período, Anos 0 a 5",
            (
                (
                    _CONSUMERS,
                    f"A {_E1} tem o menor pagamento total, pelo Mix mais baixo no Ano 5.",
                ),
                (
                    _DISTRIBUTOR,
                    f"A {_E3} tem o menor custo, R$ {thousands(first_costs[_E3])} mil, seguida de "
                    f"perto pela {_E1}, com R$ {thousands(first_costs[_E1])} mil.",
                ),
                (
                    f"{_E2}: ",
                    "Nunca fica subcontratada, mas é a mais cara por causa do não repasse "
                    "contratual.",
                ),
            ),
            f"Na {_E3} faltam 0,78 MWm no Ano 1 e na {_E1} faltam 0,55 MWm no Ano 4: erros "
            "pequenos de volume já pesam no custo.",
        ),
        _scenario_table(results.settlements[first]),
    )
    deck.table_slide(
        SlideText(
            f"9. Item 2 · {second}: A Sobra Vira Ganho",
            "Pagamento dos consumidores e custos não repassáveis no período (negativo é ganho)",
            (
                (_CONSUMERS, f"A {_E1} continua com o menor pagamento total."),
                (
                    _DISTRIBUTOR,
                    f"A {_E3} termina com ganho de R$ {thousands(gain)} mil, enquanto as outras "
                    "duas têm perda.",
                ),
                (
                    "Atenção: ",
                    "O ganho vem de vender o excedente a um PLD maior que o Mix nos últimos anos, "
                    "o que não é garantido.",
                ),
            ),
            "Este resultado depende do PLD, e é por isso que o Item 3 testa 100 cenários.",
        ),
        _scenario_table(results.settlements[second]),
    )
    deck.chart_slide(
        SlideText(
            "10. Item 2 · Custos Não Repassáveis Ano a Ano",
            "Custo da distribuidora por ano em cada cenário (valores negativos são ganhos)",
            (
                (
                    f"{second}, Ano 2: ",
                    "É o pior ano para as três. O PLD de 78,90 R$/MWh fica bem abaixo do Mix.",
                ),
                (
                    f"{second}, Anos 3 a 5: ",
                    f"O PLD supera o Mix e a sobra da {_E3} gera ganho.",
                ),
                (
                    "Melhor no Item 2: ",
                    f"{_E3} para a distribuidora e {_E1} para os consumidores, nos dois cenários.",
                ),
            ),
            f"Mostrar as barras abaixo de zero no {second} e explicar que são ganhos com a venda "
            "do excedente.",
        ),
        charts["distributor"],
    )


def _simulation_table(results: AnalysisResults) -> TableSpec:
    measures = (
        ("Valor esperado", "expected"),
        ("Desvio padrão", "std_dev"),
        ("VaR 5%", "value_at_risk"),
        ("CVaR 5%", "conditional_value_at_risk"),
    )
    table = [
        (label, {name: getattr(item.distributor_risk, key) for name, item in results.risk.items()})
        for label, key in measures
    ]
    payments = {name: item.consumer_risk.expected for name, item in results.risk.items()}
    table.append(("Pagamento esperado dos consumidores", payments))
    rows = [["Medida (R$ milhões)", *results.strategies]]
    rows += [[label, *(millions(value) for value in values.values())] for label, values in table]
    best = [(row, _best(values)) for row, (_, values) in enumerate(table, start=1)]
    return TableSpec(rows, (4.633, 2.5, 2.5, 2.5), best)


def _item_3(deck: SlideDeck, results: AnalysisResults, charts: Mapping[str, Path]) -> None:
    risk = {name: item.distributor_risk for name, item in results.risk.items()}
    total = results.config.scenario_count
    gains = {name: int((item.distributor_costs < 0).sum()) for name, item in results.risk.items()}
    weight = number(100 * break_even_tail_weight(results), 0)
    deck.table_slide(
        SlideText(
            f"11. Item 3 · Monte Carlo: {total} Cenários de PLD e Demanda",
            "Custo não repassável acumulado nos Anos 1 a 5, com os mesmos cenários para as três "
            "estratégias",
            (
                (
                    "Menor Custo Esperado: ",
                    f"{_E3}, com R$ {millions(risk[_E3].expected)} milhões. É também a que tem o "
                    "resultado mais variável.",
                ),
                (
                    "Menor Risco: ",
                    f"{_E2}, com o menor VaR e o menor CVaR. Os consumidores seguem pagando menos "
                    f"com a {_E1}.",
                ),
            ),
            "VaR de 5% é o custo na 95ª posição da ordem crescente e CVaR de 5% é a média dos "
            "cinco maiores custos.",
        ),
        _simulation_table(results),
    )
    deck.chart_slide(
        SlideText(
            "12. Item 3 · Custos Ordenados com VaR e CVaR",
            f"Os {total} cenários em ordem crescente de custo, por estratégia",
            tuple(
                (
                    f"{name}: ",
                    f"CVaR de R$ {millions(risk[name].conditional_value_at_risk)} milhões e ganho "
                    f"em {gains[name]} dos {total} cenários.",
                )
                for name in results.strategies
            ),
            "A área sombreada marca os cinco piores cenários, que formam o CVaR.",
        ),
        charts["ordered"],
    )
    deck.chart_slide(
        SlideText(
            "13. Item 3 · Custo Menor Vem com Mais Risco",
            "Curvas de custo ordenado das três estratégias (o marcador indica o VaR de cada uma)",
            (
                (
                    f"{_E3}: ",
                    "Tem os maiores ganhos nos cenários bons e as maiores perdas nos ruins.",
                ),
                (f"{_E2}: ", "Tem o menor VaR e as menores perdas médias nos piores cenários."),
                (
                    "Ponto de Troca: ",
                    f"A {_E2} passa a ser preferida à {_E3} quando o CVaR pesa mais de {weight}% "
                    "na decisão.",
                ),
            ),
            "Comparar as pontas das curvas: à esquerda os ganhos, à direita as perdas extremas.",
        ),
        charts["comparison"],
    )
    deck.chart_slide(
        SlideText(
            "14. Diagnóstico Visual: De Onde Vem o Custo",
            f"Parcelas do custo na média dos {total} cenários e na média dos cinco piores",
            (
                (
                    f"{_E1}: ",
                    "O problema é a falta de energia. A subcontratação domina os piores casos.",
                ),
                (
                    f"{_E2}: ",
                    "Na média, quase tudo é não repasse contratual, conhecido de antemão.",
                ),
                (
                    f"{_E3}: ",
                    "A sobra quase se anula na média, mas domina os piores cenários, com PLD "
                    "baixo.",
                ),
            ),
            "Em cima está o custo médio. Embaixo, o que acontece nos cinco piores cenários.",
        ),
        charts["origin"],
    )


def _closing(deck: SlideDeck, results: AnalysisResults) -> None:
    counts, seeds = results.robustness, results.robustness_seeds
    deck.text_slide(
        SlideText(
            f"15. Robustez: O Resultado se Mantém em {seeds} Repetições",
            f"A simulação foi refeita com outras {seeds} sementes, porque 100 cenários são uma "
            "amostra pequena",
            (
                (
                    "Menor Custo Esperado da Distribuidora: ",
                    f"{_E3} em {counts['expected'][_E3]} das {seeds} repetições.",
                ),
                ("Menor CVaR: ", f"{_E2} em {counts['cvar'][_E2]} das {seeds} repetições."),
                (
                    "Menor Pagamento dos Consumidores: ",
                    f"{_E1} em {counts['consumer'][_E1]} das {seeds} repetições.",
                ),
            ),
            "As conclusões se mantêm na grande maioria dos sorteios.",
        )
    )
    deck.table_slide(
        SlideText(
            "16. Melhor Estratégia por Item e por Interessado",
            "Nenhuma estratégia é a melhor para os dois lados nos três itens",
            (
                (
                    "Leitura: ",
                    f"Os consumidores ficam sempre com a {_E1}. Para a distribuidora, a escolha "
                    "muda conforme o critério: preço, custo ou risco.",
                ),
            ),
            "Usar este quadro como resumo antes da conclusão.",
        ),
        TableSpec(
            [
                ["Item", "Distribuidora", "Consumidores"],
                ["1. Preço Mix", _E1, _E1],
                ["2. Cenário 1", _E3, _E1],
                ["2. Cenário 2", _E3, _E1],
                ["3. Valor esperado", _E3, _E1],
                ["3. VaR e CVaR de 5%", _E2, _E1],
            ],
            (5.133, 3.5, 3.5),
        ),
    )
    deck.text_slide(
        SlideText(
            "17. Conclusões & Acesso ao Sistema",
            "Entrega oficial PGENE585 — PPGEE / UFAM (auditável e reprodutível)",
            (
                (
                    _CONSUMERS,
                    f"{_E1}. Tem o menor pagamento nos três itens, graças ao Preço Mix mais baixo "
                    "no Ano 5.",
                ),
                (
                    _DISTRIBUTOR,
                    f"{_E3}, com o menor custo nos dois cenários e na média da simulação, "
                    f"aceitando mais risco. Se a prioridade for limitar perdas extremas, {_E2}.",
                ),
                ("Aplicação Web Online: ", "https://energy-contracting-risk-ufam.streamlit.app/"),
                (
                    "Repositório GitHub: ",
                    "https://github.com/AldairAzevedo/energy-contracting-risk",
                ),
            ),
            "Fechar com as duas recomendações e mostrar o aplicativo, se houver tempo.",
        )
    )


def build_presentation(results: AnalysisResults, directory: Path) -> Path:
    """Gera os gráficos e o PPTX na pasta informada."""
    charts = generate_slide_charts(results, directory / "assets")
    deck = SlideDeck(_ROOT / "presentation" / "assets" / "brasao_ufam.jpg")
    _introduction(deck)
    _strategies(deck, results)
    _item_1(deck, results, charts)
    _item_2(deck, results, charts)
    _item_3(deck, results, charts)
    _closing(deck, results)
    return deck.save(directory / "slides_apresentacao.pptx")


def export_pdf(pptx_path: Path) -> Path:
    """Exporta os mesmos slides para PDF com o Microsoft PowerPoint (só no Windows)."""
    from win32com import client

    pdf_path = pptx_path.with_suffix(".pdf")
    powerpoint = client.Dispatch("PowerPoint.Application")
    document = powerpoint.Presentations.Open(str(pptx_path.resolve()), True, False, False)
    try:
        document.SaveAs(str(pdf_path.resolve()), _POWERPOINT_PDF_FORMAT)
    finally:
        document.Close()
        if powerpoint.Presentations.Count == 0:
            powerpoint.Quit()
    return pdf_path


if __name__ == "__main__":
    slides_path = build_presentation(run_analysis(SimulationConfig()), _ROOT / "presentation")
    print(f"Apresentação atualizada: {slides_path}")
    print(f"PDF atualizado: {export_pdf(slides_path)}")
