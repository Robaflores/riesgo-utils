from decimal import ROUND_HALF_UP, Decimal


def cuota(capital: Decimal, tasa_mensual: Decimal, tiempo_meses: int) -> Decimal:
    if tiempo_meses <= 0:
        raise ValueError("El tiempo debe ser al menos un mes")
    elif capital <= 0:
        raise ValueError("El capital no puede ser inferior o igual a 0")
    elif tasa_mensual < 0:
        raise ValueError("Revisa el valor de la tasa mensual para que sea positivo")
    elif tasa_mensual == 0:
        my_cuota = capital / tiempo_meses
    else:
        factor_tasa_meses = (1 + tasa_mensual) ** tiempo_meses
        my_cuota = capital * tasa_mensual * factor_tasa_meses / (factor_tasa_meses - 1)
    return my_cuota.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def tae_sin_comision(tin: Decimal) -> Decimal:
    tasa_mensual = tin / Decimal(100) / Decimal(12)
    tasa_tae = ((1 + tasa_mensual) ** 12 - 1) * 100
    return tasa_tae.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def redondeo_importe(importe: Decimal) -> Decimal:
    resultado = importe.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return resultado
