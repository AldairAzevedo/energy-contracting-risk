"""Persistência dos resultados em JSON e conferência com um novo cálculo."""

import math
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, Iterator, List, Tuple

from src.pipelines.analysis import AnalysisResults
from src.utils.json_io import read_json, write_json

RESULTS_PATH = Path("data") / "db" / "contracting_results.json"
_DECIMALS = 4


def _rounded(value: float) -> float:
    return round(float(value), _DECIMALS) + 0.0


def build_payload(results: AnalysisResults) -> Dict[str, Any]:
    """Resumo auditável dos três itens, com valores em R$ e R$/MWh."""
    return {
        "titulo": "Contratação de Energia de uma Distribuidora",
        "simulacao": asdict(results.config),
        "item1_preco_mix": {
            name: {
                "volumes_mwm": [_rounded(value) for value in mix.volumes],
                "precos_rs_mwh": [_rounded(value) for value in mix.prices],
                "media_simples": _rounded(mix.simple_average),
                "media_ponderada": _rounded(mix.weighted_average),
            }
            for name, mix in results.mix.items()
        },
        "item2_cenarios": {
            scenario: {
                name: {
                    "sobrecontratacao": _rounded(period.overcontracting_total),
                    "subcontratacao": _rounded(period.undercontracting_total),
                    "nao_repasse_contratual": _rounded(period.contractual_total),
                    "custo_nao_repassavel": _rounded(period.distributor_total),
                    "pagamento_consumidores": _rounded(period.consumer_total),
                }
                for name, period in by_strategy.items()
            }
            for scenario, by_strategy in results.settlements.items()
        },
        "item3_monte_carlo": {
            name: {
                **{key: _rounded(value) for key, value in asdict(item.distributor_risk).items()},
                "pagamento_esperado_consumidores": _rounded(item.consumer_risk.expected),
            }
            for name, item in results.risk.items()
        },
    }


def export_payload(results: AnalysisResults, root: Path) -> Path:
    """Grava o resumo em `data/db/`."""
    return write_json(root / RESULTS_PATH, build_payload(results))


def _flatten(value: Any, path: str = "") -> Iterator[Tuple[str, Any]]:
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _flatten(item, f"{path}/{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _flatten(item, f"{path}/{index}")
    else:
        yield path, value


def _same(left: Any, right: Any) -> bool:
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return math.isclose(left, right, rel_tol=1e-9, abs_tol=2 * 10**-_DECIMALS)
    return left == right


def find_mismatches(saved: Dict[str, Any], computed: Dict[str, Any]) -> List[str]:
    """Caminhos cujo valor difere ou que existem em apenas um dos lados."""
    left, right = dict(_flatten(saved)), dict(_flatten(computed))
    missing = object()
    return [
        path
        for path in sorted(left.keys() | right.keys())
        if not _same(left.get(path, missing), right.get(path, missing))
    ]


def check_payload(results: AnalysisResults, root: Path) -> List[str]:
    """Compara o JSON gravado com um novo cálculo."""
    return find_mismatches(read_json(root / RESULTS_PATH), build_payload(results))
