"""Testes da persistência em JSON e da conferência dos resultados."""

from pathlib import Path

from src.pipelines.analysis import AnalysisResults
from src.pipelines.audit import build_payload, check_payload, export_payload, find_mismatches

_ROOT = Path(__file__).resolve().parent.parent


def test_versioned_json_matches_calculation(official_results: AnalysisResults) -> None:
    """O JSON do repositório está em dia com o código."""
    assert check_payload(official_results, _ROOT) == []


def test_export_round_trip_leaves_no_temporary_file(
    official_results: AnalysisResults, tmp_path: Path
) -> None:
    """O arquivo gravado é lido sem diferenças e não deixa temporários."""
    path = export_payload(official_results, tmp_path)
    assert check_payload(official_results, tmp_path) == []
    assert [item.name for item in path.parent.iterdir()] == [path.name]


def test_changed_and_missing_values_are_reported(official_results: AnalysisResults) -> None:
    """Valor alterado e chave ausente aparecem na conferência."""
    saved = build_payload(official_results)
    saved["item1_preco_mix"]["Estratégia 1"]["media_simples"] += 1.0
    del saved["item3_monte_carlo"]["Estratégia 2"]["variance"]
    assert find_mismatches(saved, build_payload(official_results)) == [
        "/item1_preco_mix/Estratégia 1/media_simples",
        "/item3_monte_carlo/Estratégia 2/variance",
    ]
