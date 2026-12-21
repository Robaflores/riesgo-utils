from decimal import Decimal

import pytest

from riesgo_utils import prestamo


def test_prestamo_cero_meses_falla_value() -> None:
    with pytest.raises(ValueError):
        prestamo.Prestamo(Decimal(10000), Decimal("3.5"), 0)


def test_prestamo_capital_negativo_value() -> None:
    with pytest.raises(ValueError):
        prestamo.Prestamo(-10000, 0, 12)


def test_prestamo_cuota_negativa_value() -> None:
    with pytest.raises(ValueError):
        prestamo.Prestamo(10000, -1, 12)


def test_amort_tiempo_importe_mayor_pdte(prestamo_base48: prestamo.Prestamo) -> None:
    with pytest.raises(ValueError):
        prestamo_base48.amortizar(25, Decimal(90000), "tiempo")


def test_amort_cuota_importe_mayor_pdte(prestamo_base48: prestamo.Prestamo) -> None:
    with pytest.raises(ValueError):
        prestamo_base48.amortizar(25, Decimal(90000), "cuota")


def test_numero_de_filas_cuadro(cuadro: list[prestamo.Cuota]) -> None:
    assert len(cuadro) == 12


def test_intereses_primera_fila_cuadro(cuadro) -> None:
    # 10.000 * 0,005 = 50,00 €
    assert cuadro[0].interes_mes == Decimal("50.00")


def test_pendiente_final_cero_cuadro(cuadro) -> None:
    assert cuadro[-1].capital_pendiente == Decimal(0)


def test_suma_amortizaciones_igual_capital_cuadro(cuadro) -> None:
    assert sum(row.amortizacion_mes for row in cuadro) == Decimal(10000)


def test_suma_cuotas_capital_mas_intereses_cuadro(cuadro) -> None:
    # 10.000 + 327,96 = 10.327,96 €
    assert sum(row.importe_mes for row in cuadro) == Decimal("10327.96")


def test_cada_fila_cuota_igual_interes_mas_amortizacion_cuadro(cuadro) -> None:
    for fila in cuadro:
        assert fila.importe_mes == pytest.approx(
            fila.amortizacion_mes + fila.interes_mes
        )


def int_pagados(cuadro) -> Decimal:
    return sum(fila.interes_mes for fila in cuadro)


def test_amort_ahorro_intereses_modo_cuota(prestamo_base: prestamo.Prestamo) -> None:
    ahorro = int_pagados(prestamo_base.cuadro()) - int_pagados(
        prestamo_base.amortizar(6, Decimal(2000), "cuota")
    )
    assert ahorro == Decimal("35.15")


def test_amort_ahorro_intereses_modo_tiempo(prestamo_base: prestamo.Prestamo) -> None:
    ahorro = int_pagados(prestamo_base.cuadro()) - int_pagados(
        prestamo_base.amortizar(6, Decimal(2000), "tiempo")
    )
    assert ahorro == Decimal("53.12")


def test_amort_tiempo_ahorra_mas_q_cuota(prestamo_base48: prestamo.Prestamo) -> None:
    cuota_test = int_pagados(prestamo_base48.amortizar(12, Decimal(5000), "cuota"))
    time_test = int_pagados(prestamo_base48.amortizar(12, Decimal(5000), "tiempo"))
    assert time_test < cuota_test < int_pagados(prestamo_base48.cuadro())


def test_check_sin_intereses_no_hay_ahorro() -> None:
    prest = prestamo.Prestamo(Decimal(10000), Decimal(0), 12)
    assert int_pagados(prest.cuadro()) - int_pagados(
        prest.amortizar(6, Decimal(2000), "tiempo")
    ) == Decimal(0)


def test_func_intereses_tot_mes_prest(prestamo_base_tot: prestamo.Prestamo) -> None:
    assert prestamo_base_tot.intereses_totales() == Decimal("661.86")


def test_func_amortizado_tot_mes_prest(prestamo_base_tot: prestamo.Prestamo) -> None:
    assert prestamo_base_tot.amortizado_mes_total() == Decimal(10000)


def test_func_importe_pagado_tot_mes_prest(
    prestamo_base_tot: prestamo.Prestamo,
) -> None:
    assert prestamo_base_tot.importe_mes_total() == Decimal("10661.86")
