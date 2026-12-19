"""Atualização do sumário e exportação do DOCX para PDF com o Microsoft Word."""

from pathlib import Path
from typing import List, Sequence, Tuple

import pymupdf

_WORD_PDF_FORMAT = 17
_WORD_DISCARD_CHANGES = 0
_WORD_HEADING_BOOKMARKS = 1
_FULL_WIDTH_SHARE = 0.95


def export_pdf(docx_path: Path, pdf_path: Path, figures: Sequence[Path]) -> Path:
    """Gera o PDF e recoloca as figuras, que o Word reduz a 200 DPI, na resolução original."""
    draft_path = pdf_path.with_suffix(".tmp")
    _print_with_word(docx_path, draft_path)
    with pymupdf.open(draft_path, filetype="pdf") as document:
        placed = _figure_references(document)
        if len(placed) != len(figures):
            raise ValueError("O PDF não contém a quantidade esperada de figuras.")
        for (page_number, reference), figure in zip(placed, figures):
            document[page_number].replace_image(reference, filename=str(figure))
        document.save(pdf_path, garbage=4, deflate=True)
    draft_path.unlink()
    return pdf_path


def _print_with_word(docx_path: Path, pdf_path: Path) -> None:
    """Atualiza os campos e exporta o documento em uma instância própria do Word."""
    from win32com import client

    word = client.DispatchEx("Word.Application")
    try:
        word.Visible = False
        document = word.Documents.Open(str(docx_path.resolve()))
        for contents in document.TablesOfContents:
            contents.Update()
        document.Save()
        document.ExportAsFixedFormat(
            str(pdf_path.resolve()), _WORD_PDF_FORMAT, CreateBookmarks=_WORD_HEADING_BOOKMARKS
        )
        document.Close(_WORD_DISCARD_CHANGES)
    finally:
        word.Quit(_WORD_DISCARD_CHANGES)


def _figure_references(document: pymupdf.Document) -> List[Tuple[int, int]]:
    """Página e referência de cada figura, na ordem do texto, sem os fundos de página inteira."""
    found = []
    for page in document:
        for image in page.get_images():
            for area in page.get_image_rects(image[0]):
                if area.width < _FULL_WIDTH_SHARE * page.rect.width:
                    found.append((page.number, area.y0, image[0]))
    return [(page_number, reference) for page_number, _, reference in sorted(found)]
