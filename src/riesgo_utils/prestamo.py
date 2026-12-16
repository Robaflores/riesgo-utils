# prestamo
from dataclasses import dataclass, replace

from riesgo_utils.finanzas import cuota as calculo_cuota
from riesgo_utils.finanzas import redondeo_importe as redondeo
from riesgo_utils.finanzas import tae_sin_comision as tae_sin


@dataclass(frozen=True)
class Cuota:  # dataclass Cuota con número, importe, intereses, amortización y capital pte
    numero: int
    importe_mes: float
    interes_mes: float
    amortizacion_mes: float
    capital_pendiente: float


# Prestamo convierte el TIN en tasa mensual (TIN / 100 / 12)
# y llama a tu cuota(), que ya trabaja en meses.
# cuadro, amortizar, intereses_totales, total_pagado
class Prestamo:
    def __init__(self, capital, tin, plazos):
        if capital <= 0:
            raise ValueError("El capital debe ser positivo")
        if plazos <= 0:
            raise ValueError("El plazo debe ser al menos un mes")
        if tin < 0:
            raise ValueError("El TIN debe ser un porcentaje positivo")
        self.capital = capital
        self.tin = tin
        self.tasa_mensual = tin / 100 / 12
        self.plazos = plazos

    def cuadro(self):
        lista_cuotas = []
        cuota_mensual = redondeo(
            calculo_cuota(self.capital, self.tasa_mensual, self.plazos)
        )
        capital_pendiente = redondeo(self.capital)
        for i in range(1, self.plazos + 1):
            interes_mes = redondeo(capital_pendiente * self.tasa_mensual)
            amortizacion_mes = redondeo(
                min(cuota_mensual - interes_mes, capital_pendiente)
            )
            if i == self.plazos:
                amortizacion_mes = capital_pendiente
            capital_pendiente = redondeo(capital_pendiente - amortizacion_mes)
            numero = i
            importe_mes = cuota_mensual
            # Ajuste por decimales en el último mes
            if i == self.plazos:
                importe_mes = redondeo(amortizacion_mes + interes_mes)
            lista_cuotas.append(
                Cuota(
                    numero,
                    importe_mes,
                    interes_mes,
                    amortizacion_mes,
                    capital_pendiente,
                )
            )
        return lista_cuotas

    def amortizar(self, mes, importe, modo):
        if importe <= 0:
            raise ValueError("Se debe amortizar un valor positivo mayor a 0")
        if not 1 <= mes < self.plazos:
            raise ValueError("No se puede amortizar desde un mes mayor a inicial")
        if modo not in ("cuota", "tiempo"):
            raise ValueError("El modo de amortización debe ser cuota o tiempo")
        original = self.cuadro()  # entrada: siempre el préstamo calculado
        pendiente = original[mes - 1].capital_pendiente
        capital_pendiente = pendiente - importe
        if importe > pendiente:
            raise ValueError("No se puede amortizar más que el prestamo pendiente")
        filas = original[: mes - 1] + [
            replace(original[mes - 1], capital_pendiente=capital_pendiente)
        ]
        if capital_pendiente <= 0:
            return filas
        if modo == "tiempo":
            cuota_mensual = original[mes - 1].importe_mes
            numero = mes + 1
            while capital_pendiente > 0:
                interes_mes = redondeo(capital_pendiente * self.tasa_mensual)
                amortizacion_mes = redondeo(
                    min(cuota_mensual - interes_mes, capital_pendiente)
                )
                capital_pendiente = redondeo(capital_pendiente - amortizacion_mes)
                importe_mes = redondeo(amortizacion_mes + interes_mes)
                filas.append(
                    Cuota(
                        numero,
                        importe_mes,
                        interes_mes,
                        amortizacion_mes,
                        capital_pendiente,
                    )
                )
                numero += 1
        else:
            nueva_cuota = calculo_cuota(
                pendiente - importe, self.tasa_mensual, self.plazos - mes
            )

            for i in range(mes + 1, original[-1].numero + 1):
                interes_mes = redondeo(capital_pendiente * self.tasa_mensual)
                amortizacion_mes = redondeo(
                    min(nueva_cuota - interes_mes, capital_pendiente)
                )
                numero = i
                importe_mes = nueva_cuota
                # Ajuste por decimales en el último mes
                if i == self.plazos:
                    amortizacion_mes = capital_pendiente
                    importe_mes = redondeo(amortizacion_mes + interes_mes)
                capital_pendiente = redondeo(capital_pendiente - amortizacion_mes)
                filas.append(
                    Cuota(
                        numero,
                        importe_mes,
                        interes_mes,
                        amortizacion_mes,
                        capital_pendiente,
                    )
                )
        return filas

    def intereses_totales(self, cuadro=None):
        cuadro_calculo = cuadro if cuadro is not None else self.cuadro()
        return sum(f.interes_mes for f in cuadro_calculo)

    def amortizado_mes_total(self, cuadro=None):
        cuadro_calculo = cuadro if cuadro is not None else self.cuadro()
        return sum(f.amortizacion_mes for f in cuadro_calculo)

    def importe_mes_total(self, cuadro=None):
        cuadro_calculo = cuadro if cuadro is not None else self.cuadro()
        return sum(f.importe_mes for f in cuadro_calculo)

    def total_pagado(self, cuadro=None):
        cuadro_calculo = cuadro if cuadro is not None else self.cuadro()
        return float(self.capital + self.intereses_totales(cuadro_calculo))

    def tae_sin_comisiones(self):
        return tae_sin(self.tin)
