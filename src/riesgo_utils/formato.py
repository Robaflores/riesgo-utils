from decimal import Decimal

from riesgo_utils.finanzas import redondeo_importe


def format_importe(importe: Decimal) -> str:
    saldo = redondeo_importe(importe)
    importe_formateado = f"{saldo:.2f}"
    return importe_formateado.replace(".", ",")


def format_euro(importe: Decimal) -> str:
    euros = format_importe(importe) + " €"
    return euros
