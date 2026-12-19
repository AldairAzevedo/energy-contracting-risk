"""Ponto de entrada raiz para o deploy no Streamlit Community Cloud."""

import sys
from pathlib import Path

ROOT_DIR = str(Path(__file__).resolve().parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.ui.app import main  # noqa: E402

if __name__ == "__main__":
    main()
