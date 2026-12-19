"""Construção de documentos DOCX no padrão acadêmico (A4, margens e legendas ABNT)."""

import re
from io import BytesIO
from pathlib import Path
from typing import Mapping, Optional, Sequence, Tuple

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph
from docx.text.run import Run

from src.ui.theme import (
    BLUE,
    BORDER,
    DARK,
    HEADER_TEXT,
    LIGHT_BACKGROUND,
    MUTED,
    NAVY,
    WHITE,
)

_FONT = "Arial"
_BODY_SIZE = Pt(12)
_CAPTION_SIZE = Pt(10)
_TEXT_WIDTH_CM = 16.0
_HEADING_STYLES = {1: (Pt(14), NAVY), 2: (Pt(12), BLUE)}
_PAGE_SIZE_CM = (21.0, 29.7)
_NON_BREAKING_SPACE = "\u00a0"
_UNIT_GAP = re.compile(
    r"(?<=R\$) (?=[\d\u2212])"
    r"|(?<=Estratégia) (?=\d)|(?<=Cenário) (?=\d)|(?<=Ano) (?=\d)"
    r"|(?<=\d) (?=(?:milhões|milhão|mil|MWm|R\$/MWh)\b)"
)


def _color(value: str) -> RGBColor:
    return RGBColor.from_string(value.lstrip("#"))


def keep_units_together(text: str) -> str:
    """Impede a quebra de linha entre um número e a moeda, a unidade ou o rótulo dele."""
    return _UNIT_GAP.sub(_NON_BREAKING_SPACE, text)


class ReportBuilder:
    """Acrescenta capa, textos, tabelas e figuras numeradas a um documento."""

    def __init__(self, title: str, author: str) -> None:
        self._document = Document()
        self._document.core_properties.title = title
        self._document.core_properties.author = author
        self._document.core_properties.language = "pt-BR"
        self._table_count = 0
        self._figure_count = 0
        self._configure_page()
        self._configure_styles()

    def page_background(self, image: BytesIO, description: str) -> None:
        """Cobre a página atual com uma imagem atrás do texto."""
        paragraph = self._document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(0)
        self._add_background(paragraph, image, _PAGE_SIZE_CM, description)

    def cover_line(
        self, text: str, size: float, color: str, bold: bool = False, space_before: float = 0
    ) -> None:
        """Linha de texto da capa, alinhada à esquerda."""
        paragraph = self._document.add_paragraph()
        layout = paragraph.paragraph_format
        layout.alignment = WD_ALIGN_PARAGRAPH.LEFT
        layout.first_line_indent = Cm(0)
        layout.line_spacing = 1.1
        layout.space_before = Pt(space_before)
        self._add_run(paragraph, text, size, color, bold)

    def table_of_contents(self, title: str) -> None:
        """Insere o sumário como campo do Word."""
        paragraph = self._document.add_paragraph()
        paragraph.paragraph_format.first_line_indent = Cm(0)
        self._add_run(paragraph, title, 14, NAVY, bold=True)
        contents = self._document.add_paragraph()
        contents.paragraph_format.first_line_indent = Cm(0)
        self._add_field(contents.add_run(), r'TOC \o "1-2" \h \z \u')

    def body_section(self, band: BytesIO, band_height_cm: float, tag: str, author: str) -> None:
        """Abre a seção de conteúdo com a faixa institucional e o rodapé numerado."""
        section = self._document.add_section()
        section.header.is_linked_to_previous = section.footer.is_linked_to_previous = False
        section.header_distance = Cm(0.3)
        header = section.header.paragraphs[0]
        self._add_background(header, band, (_PAGE_SIZE_CM[0], band_height_cm), "")
        self._add_run(header, tag, 9, HEADER_TEXT, bold=True)
        footer = section.footer.paragraphs[0]
        footer.paragraph_format.tab_stops.clear_all()
        footer.paragraph_format.tab_stops.add_tab_stop(Cm(_TEXT_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT)
        self._add_run(footer, f"{author}\t", 9, MUTED)
        self._add_run(footer, "Página ", 9, NAVY, bold=True)
        self._add_field(self._add_run(footer, "", 9, NAVY, bold=True), "PAGE")
        self._add_run(footer, " / ", 9, NAVY, bold=True)
        self._add_field(self._add_run(footer, "", 9, NAVY, bold=True), "NUMPAGES")

    def heading(self, text: str, level: int = 1, new_page: bool = False) -> None:
        """Título de seção."""
        paragraph = self._document.add_heading(text, level)
        paragraph.paragraph_format.page_break_before = new_page

    def paragraph(self, text: str) -> None:
        """Parágrafo justificado de corpo de texto."""
        self._document.add_paragraph(keep_units_together(text))

    def bullets(self, items: Sequence[str]) -> None:
        """Lista com marcadores."""
        for item in items:
            paragraph = self._document.add_paragraph(keep_units_together(item), style="List Bullet")
            paragraph.paragraph_format.first_line_indent = Cm(-0.6)
            paragraph.paragraph_format.left_indent = Cm(1.2)

    def card(self, label: str, text: str, accent: str) -> None:
        """Quadro de destaque com faixa lateral colorida."""
        table = self._document.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        cell = table.rows[0].cells[0]
        cell.width = Cm(_TEXT_WIDTH_CM)
        self._set_row_flag(table.rows[0]._tr, "w:cantSplit")
        self._set_borders(
            cell,
            {
                "top": (BORDER, 4),
                "left": (accent, 48),
                "bottom": (BORDER, 4),
                "right": (BORDER, 4),
            },
        )
        self._shade(cell, LIGHT_BACKGROUND)
        paragraph = cell.paragraphs[0]
        layout = paragraph.paragraph_format
        layout.first_line_indent = Cm(0)
        layout.left_indent = layout.right_indent = Cm(0.2)
        layout.line_spacing = 1.25
        layout.space_before = layout.space_after = Pt(6)
        self._add_run(paragraph, f"{label}: ", 11, NAVY, bold=True)
        self._add_run(paragraph, keep_units_together(text), 11, DARK)
        spacer = self._document.add_paragraph()
        spacer.paragraph_format.line_spacing = Pt(8)
        spacer.paragraph_format.space_after = Pt(0)

    def table(
        self,
        caption: str,
        header: Sequence[str],
        rows: Sequence[Sequence[str]],
        first_width_cm: float = 3.2,
        font_size: float = 9.5,
        note: Optional[str] = None,
        keep_together: bool = True,
    ) -> None:
        """Tabela com legenda numerada acima e fonte abaixo."""
        self._table_count += 1
        self._caption(f"Tabela {self._table_count} – {caption}", keep_with_next=True)
        table = self._document.add_table(rows=1 + len(rows), cols=len(header))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        width = (_TEXT_WIDTH_CM - first_width_cm) / (len(header) - 1)
        widths = [first_width_cm] + [width] * (len(header) - 1)
        for row, values in zip(table.rows, [header, *rows]):
            for column, (cell, value) in enumerate(zip(row.cells, values)):
                cell.width = Cm(widths[column])
                self._fill_cell(cell, value, font_size, is_first=column == 0)
        for column, value in zip(table.columns, widths):
            column.width = Cm(value)
        self._style_table(table, keep_together)
        self._source(note)

    def figure(self, caption: str, path: Path, alt_text: str, width_cm: float = 15.5) -> None:
        """Figura com legenda numerada acima e fonte abaixo."""
        self._figure_count += 1
        self._caption(f"Figura {self._figure_count} – {caption}", keep_with_next=True)
        paragraph = self._document.add_paragraph()
        self._center(paragraph)
        paragraph.paragraph_format.keep_with_next = True
        shape = paragraph.add_run().add_picture(str(path), width=Cm(width_cm))
        shape._inline.docPr.set("descr", alt_text)
        self._source(None)

    def save(self, path: Path) -> Path:
        """Grava o documento."""
        path.parent.mkdir(parents=True, exist_ok=True)
        self._document.save(str(path))
        return path

    def _configure_page(self) -> None:
        section = self._document.sections[0]
        section.page_width, section.page_height = (Cm(side) for side in _PAGE_SIZE_CM)
        section.top_margin = section.left_margin = Cm(3)
        section.bottom_margin = section.right_margin = Cm(2)

    def _configure_styles(self) -> None:
        normal = self._document.styles["Normal"]
        self._set_font(normal, _BODY_SIZE)
        layout = normal.paragraph_format
        layout.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        layout.first_line_indent = Cm(1.25)
        layout.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        layout.space_after = Pt(6)
        normal.font.color.rgb = _color(DARK)
        for name in ("Header", "Footer"):
            self._document.styles[name].paragraph_format.first_line_indent = Cm(0)
        for level, (size, color) in _HEADING_STYLES.items():
            style = self._document.styles[f"Heading {level}"]
            self._set_font(style, size)
            style.font.bold = True
            style.font.color.rgb = _color(color)
            style.paragraph_format.first_line_indent = Cm(0)
            style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            style.paragraph_format.space_before = Pt(14)
            style.paragraph_format.space_after = Pt(8)
            style.paragraph_format.keep_with_next = True

    @staticmethod
    def _set_font(style: object, size: Pt) -> None:
        style.font.name = _FONT
        style.font.size = size
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for attribute in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            fonts.attrib.pop(qn(attribute), None)
        for attribute in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            fonts.set(qn(attribute), _FONT)

    @staticmethod
    def _center(paragraph: Paragraph) -> None:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.line_spacing = 1.0

    @staticmethod
    def _add_field(run: Run, instruction: str) -> None:
        for kind in ("begin", "separate", "end"):
            if kind == "separate":
                text = OxmlElement("w:instrText")
                text.set(qn("xml:space"), "preserve")
                text.text = instruction
                run._r.append(text)
            marker = OxmlElement("w:fldChar")
            marker.set(qn("w:fldCharType"), kind)
            run._r.append(marker)

    def _caption(self, text: str, keep_with_next: bool) -> None:
        paragraph = self._document.add_paragraph()
        self._center(paragraph)
        paragraph.paragraph_format.space_before = Pt(8)
        paragraph.paragraph_format.space_after = Pt(4)
        paragraph.paragraph_format.keep_with_next = keep_with_next
        run = paragraph.add_run(text)
        run.bold = True
        run.font.size = _CAPTION_SIZE
        run.font.color.rgb = _color(NAVY)

    def _source(self, note: Optional[str]) -> None:
        paragraph = self._document.add_paragraph()
        self._center(paragraph)
        paragraph.paragraph_format.space_before = Pt(3)
        paragraph.paragraph_format.space_after = Pt(12)
        suffix = f" {note}" if note else ""
        self._add_run(paragraph, f"Fonte: elaborado pelo autor.{suffix}", 9, MUTED)

    @staticmethod
    def _fill_cell(cell: _Cell, text: str, font_size: float, is_first: bool) -> None:
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if is_first else WD_ALIGN_PARAGRAPH.CENTER
        layout = paragraph.paragraph_format
        layout.first_line_indent = Cm(0)
        layout.line_spacing = 1.0
        layout.space_before = layout.space_after = Pt(font_size / 5)
        paragraph.add_run(text).font.size = Pt(font_size)

    def _style_table(self, table: Table, keep_together: bool) -> None:
        last = len(table.rows) - 1
        edges = {edge: (BORDER, 4) for edge in ("top", "left", "bottom", "right")}
        for index, row in enumerate(table.rows):
            self._set_row_flag(row._tr, "w:cantSplit")
            for cell in row.cells:
                self._set_borders(cell, edges)
                if index % 2 == 0:
                    self._shade(cell, LIGHT_BACKGROUND if index else NAVY)
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                cell.paragraphs[0].paragraph_format.keep_with_next = keep_together or index == last
        self._set_row_flag(table.rows[0]._tr, "w:tblHeader")
        for cell in table.rows[0].cells:
            for run in cell.paragraphs[0].runs:
                run.bold = True
                run.font.color.rgb = _color(WHITE)

    @staticmethod
    def _add_run(
        paragraph: Paragraph, text: str, size: float, color: str, bold: bool = False
    ) -> Run:
        run = paragraph.add_run(text)
        run.bold = bold
        run.font.size = Pt(size)
        run.font.color.rgb = _color(color)
        return run

    @staticmethod
    def _add_background(
        paragraph: Paragraph, image: BytesIO, size_cm: Tuple[float, float], description: str
    ) -> None:
        """Ancora a imagem no canto superior esquerdo da página, atrás do texto."""
        inline = paragraph.add_run().add_picture(image, Cm(size_cm[0]), Cm(size_cm[1]))._inline
        inline.docPr.set("descr", description)
        anchor = OxmlElement("wp:anchor")
        attributes = {
            "distT": "0",
            "distB": "0",
            "distL": "0",
            "distR": "0",
            "simplePos": "0",
            "relativeHeight": "0",
            "behindDoc": "1",
            "locked": "1",
            "layoutInCell": "1",
            "allowOverlap": "1",
        }
        for name, value in attributes.items():
            anchor.set(name, value)
        origin = OxmlElement("wp:simplePos")
        origin.set("x", "0")
        origin.set("y", "0")
        anchor.append(origin)
        for tag in ("wp:positionH", "wp:positionV"):
            position = OxmlElement(tag)
            position.set("relativeFrom", "page")
            offset = OxmlElement("wp:posOffset")
            offset.text = "0"
            position.append(offset)
            anchor.append(position)
        for child in list(inline):
            anchor.append(child)
            if child.tag == qn("wp:extent"):
                anchor.append(OxmlElement("wp:wrapNone"))
        inline.getparent().replace(inline, anchor)

    @staticmethod
    def _set_row_flag(row: object, tag: str) -> None:
        row.get_or_add_trPr().append(OxmlElement(tag))

    @staticmethod
    def _shade(cell: _Cell, color: str) -> None:
        shading = OxmlElement("w:shd")
        shading.set(qn("w:val"), "clear")
        shading.set(qn("w:color"), "auto")
        shading.set(qn("w:fill"), color.lstrip("#"))
        cell._tc.get_or_add_tcPr().append(shading)

    @staticmethod
    def _set_borders(cell: _Cell, edges: Mapping[str, Tuple[str, int]]) -> None:
        borders = OxmlElement("w:tcBorders")
        for edge, (color, width) in edges.items():
            element = OxmlElement(f"w:{edge}")
            element.set(qn("w:val"), "single")
            element.set(qn("w:sz"), str(width))
            element.set(qn("w:space"), "0")
            element.set(qn("w:color"), color.lstrip("#"))
            borders.append(element)
        cell._tc.get_or_add_tcPr().append(borders)
