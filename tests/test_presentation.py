"""Testes da apresentação em slides e dos seus downloads no aplicativo."""

from pathlib import Path

import pytest
from pptx import Presentation
from streamlit.testing.v1 import AppTest

from presentation.gerar_slides import build_presentation
from src.pipelines.analysis import run_analysis
from src.pipelines.monte_carlo import SimulationConfig

_ROOT = Path(__file__).resolve().parent.parent
_SAVED_SLIDES = _ROOT / "presentation" / "slides_apresentacao.pptx"


def _slide_texts(path: Path) -> list[str]:
    texts = []
    for slide in Presentation(str(path)).slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                texts.append(shape.text_frame.text)
            elif shape.has_table:
                texts += [cell.text for cell in shape.table.iter_cells()]
    return texts


def test_saved_slides_match_a_new_calculation(tmp_path: Path) -> None:
    """O PPTX gravado tem os mesmos textos e números de uma nova geração."""
    (tmp_path / "assets").mkdir()
    rebuilt = build_presentation(run_analysis(SimulationConfig()), tmp_path)
    assert _slide_texts(rebuilt) == _slide_texts(_SAVED_SLIDES)


@pytest.mark.parametrize("extension", ["pdf", "pptx"])
def test_slides_are_available_for_download(extension: str) -> None:
    """A Central de Downloads oferece a apresentação nos dois formatos."""
    app = AppTest.from_file(str(_ROOT / "streamlit_app.py"), default_timeout=60).run()
    app.toggle(key="sidebar_load_downloads").set_value(True).run()
    assert not app.exception
    labels = [button.proto.label for button in app.get("download_button")]
    assert any("Slides" in label and extension.upper() in label for label in labels)
