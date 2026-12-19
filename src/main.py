"""Executa a análise completa e gera tabelas, gráficos e relatório."""

import argparse
import logging
import sys
from pathlib import Path

from src.pipelines.analysis import run_analysis
from src.pipelines.audit import check_payload, export_payload
from src.pipelines.export import export_tables
from src.pipelines.monte_carlo import SimulationConfig
from src.ui.charts import generate_charts
from src.ui.pdf_export import export_pdf
from src.ui.report import build_report

_ROOT = Path(__file__).resolve().parent.parent
_REPORT_NAME = "Relatorio_PGENE585_Aldair_Azevedo"

logger = logging.getLogger(__name__)


def _check() -> int:
    mismatches = check_payload(run_analysis(SimulationConfig(), robustness_seeds=0), _ROOT)
    for path in mismatches:
        logger.error("Valor diferente: %s", path)
    if not mismatches:
        logger.info("JSON íntegro: todos os valores conferem com um novo cálculo.")
    return int(bool(mismatches))


def main() -> None:
    """Ponto de entrada da linha de comando."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sem-pdf", action="store_true", help="gera apenas o DOCX (sem o Word)")
    parser.add_argument("--check", action="store_true", help="confere o JSON gravado e encerra")
    arguments = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    if arguments.check:
        sys.exit(_check())
    results = run_analysis(SimulationConfig())
    export_tables(results, _ROOT / "results")
    export_payload(results, _ROOT)
    charts = generate_charts(results, _ROOT / "results")
    report_dir = _ROOT / "report"
    crest = report_dir / "assets" / "brasao_ufam.jpg"
    docx_path = build_report(results, charts, crest, report_dir / f"{_REPORT_NAME}.docx")
    logger.info("DOCX gerado: %s", docx_path)
    if not arguments.sem_pdf:
        pdf_path = export_pdf(docx_path, docx_path.with_suffix(".pdf"), list(charts.values()))
        logger.info("PDF gerado: %s", pdf_path)


if __name__ == "__main__":
    main()
