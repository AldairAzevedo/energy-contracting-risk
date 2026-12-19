"""Gravação de tabelas em CSV no padrão brasileiro (ponto e vírgula e vírgula decimal)."""

import csv
from pathlib import Path
from typing import Sequence, Union

Cell = Union[str, int, float]


def _to_text(value: Cell, decimals: int) -> str:
    if isinstance(value, float):
        rounded = round(value, decimals) + 0.0
        return f"{rounded:.{decimals}f}".replace(".", ",")
    return str(value)


def write_table(
    path: Path, header: Sequence[str], rows: Sequence[Sequence[Cell]], decimals: int = 2
) -> Path:
    """Grava a tabela e devolve o caminho do arquivo."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter=";", lineterminator="\n")
        writer.writerow(header)
        writer.writerows([_to_text(cell, decimals) for cell in row] for row in rows)
    return path
