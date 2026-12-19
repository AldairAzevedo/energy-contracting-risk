"""Leitura e gravação atômica de JSON."""

import json
import os
from pathlib import Path
from typing import Any, Dict


def write_json(path: Path, payload: Dict[str, Any]) -> Path:
    """Grava em arquivo temporário e substitui o destino de uma só vez."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    temporary.write_text(text + "\n", encoding="utf-8", newline="\n")
    os.replace(temporary, path)
    return path


def read_json(path: Path) -> Dict[str, Any]:
    """Lê um arquivo JSON em UTF-8."""
    return json.loads(path.read_text(encoding="utf-8"))
