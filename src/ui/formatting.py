"""Formatação numérica no padrão brasileiro."""

THOUSAND = 1e3
MILLION = 1e6


def number(value: float, decimals: int = 2) -> str:
    """Número com separador de milhar em ponto e decimal em vírgula."""
    rounded = round(float(value), decimals) + 0.0
    text = f"{rounded:,.{decimals}f}"
    return text.translate(str.maketrans({",": ".", ".": ",", "-": "\u2212"}))


def thousands(value: float, decimals: int = 1) -> str:
    """Valor em R$ mil, sem o símbolo da moeda."""
    return number(value / THOUSAND, decimals)


def millions(value: float, decimals: int = 2) -> str:
    """Valor em R$ milhões, sem o símbolo da moeda."""
    return number(value / MILLION, decimals)
