from decimal import ROUND_HALF_UP, Decimal


def cuota(capital, tasa_mensual, tiempo_meses):
    if tiempo_meses <= 0:
        raise ValueError("El tiempo debe ser al menos un mes")
    elif capital < 0:
        raise ValueError ("El capital no puede ser inferior a 0")    
    elif tasa_mensual < 0:
        raise ValueError ("Revisa el valor de la tasa mensual para que sea positivo")
    elif tasa_mensual == 0:
        my_cuota=capital/tiempo_meses
    else:
        factor_tasa_meses = (1 + tasa_mensual) ** tiempo_meses   
        my_cuota=(capital
                * tasa_mensual
                * factor_tasa_meses
                / (factor_tasa_meses - 1) 
                )
    return my_cuota

def tae_sin_comision(tin):
    tasa_mensual = tin / 100 / 12
    tasa_tae = ((1 + tasa_mensual)**12 - 1) * 100
    return tasa_tae

def redondeo_importe(importe):
    resultado= float(Decimal(str(importe)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    return resultado