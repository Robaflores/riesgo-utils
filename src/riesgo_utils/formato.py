from decimal import Decimal

from riesgo_utils.finanzas import redondeo_importe


def format_importe(importe: Decimal) -> str:
    saldo = redondeo_importe(importe)
    importe_formateado = f"{saldo:.2f}".replace(".", ",")
    if importe_formateado == "-0,00":
        importe_formateado = "0,00"
    return importe_formateado


def format_euro(importe: Decimal) -> str:
    euros = format_importe(importe) + " €"
    return euros
