from decimal import Decimal

import pytest

from riesgo_utils import prestamo
from riesgo_utils.prestamo import ModoAmortizacion


@pytest.mark.parametrize(
    "capital, tin, plazos, mensaje",
    [
        pytest.param(Decimal(10000), Decimal("0.005"), 0, "plazo", id="0 meses"),
        pytest.param(Decimal(-12000), Decimal(0), 12, "capital", id="capital negativo"),
        pytest.param(
            Decimal(10000), Decimal("0.005"), -1, "plazo", id="meses negativo"
        ),
        pytest.param(Decimal(12000), Decimal(-1), 12, "TIN", id="tin negativo"),
        pytest.param(Decimal(0), Decimal(1), 11, "capital", id="capital cero"),
    ],
)
def test_prestamo_err_value(
    capital: Decimal, tin: Decimal, plazos: int, mensaje: str
) -> None:
    with pytest.raises(ValueError, match=mensaje):
        prestamo.Prestamo(capital, tin, plazos)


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


def test_func_importe_pagado_total(prestamo_base_tot: prestamo.Prestamo) -> None:
    assert prestamo_base_tot.total_pagado() == Decimal("10661.86")


def test_tae_sin_comisiones(prestamo_base: prestamo.Prestamo) -> None:
    assert prestamo_base.tae_sin_comisiones() == Decimal("6.17")


@pytest.mark.parametrize("mes", [1, 6, 11])
@pytest.mark.parametrize("modo", ["tiempo", "cuota"])
def test_amort_un_centimo_sobre_pendiente_falla(
    prestamo_base: prestamo.Prestamo, mes: int, modo: ModoAmortizacion
) -> None:
    pendiente = prestamo_base.cuadro()[mes - 1].capital_pendiente
    with pytest.raises(ValueError, match="pendiente"):
        prestamo_base.amortizar(mes, pendiente + Decimal("0.01"), modo)


@pytest.mark.parametrize("mes", [1, 6, 11])
@pytest.mark.parametrize("modo", ["tiempo", "cuota"])
def test_amort_igual_al_pendiente_liquida(
    prestamo_base: prestamo.Prestamo, mes: int, modo: ModoAmortizacion
) -> None:
    pendiente = prestamo_base.cuadro()[mes - 1].capital_pendiente
    filas = prestamo_base.amortizar(mes, pendiente, modo)
    assert filas[-1].capital_pendiente == Decimal(0)


@pytest.mark.parametrize(
    "mes, importe, modo, mensaje",
    [
        pytest.param(6, Decimal(0), "cuota", "positivo", id="importe cero"),
        pytest.param(6, Decimal(-10), "tiempo", "positivo", id="importe negativo"),
        pytest.param(0, Decimal(1000), "tiempo", "mes", id="mes cero"),
        pytest.param(-1, Decimal(1000), "cuota", "mes", id="mes negativo"),
        pytest.param(12, Decimal(1000), "tiempo", "mes", id="mes_igual_plazos"),
        pytest.param(13, Decimal(1000), "cuota", "mes", id="mes mayor plazos"),
        pytest.param(6, Decimal(1000), "anual", "modo", id="modo desconocido"),
        pytest.param(6, Decimal(1000), "TIEMPO", "modo", id="modo en mayuscula"),
        pytest.param(6, Decimal(1000), "", "modo", id="modo nulo"),
        pytest.param(
            6, Decimal(100000), "cuota", "pendiente", id="importe_mayor_pendiente"
        ),
    ],
)
def test_amortizacion_err(
    prestamo_base: prestamo.Prestamo,
    mes: int,
    importe: Decimal,
    modo: ModoAmortizacion,
    mensaje: str,
) -> None:
    with pytest.raises(ValueError, match=mensaje):
        prestamo_base.amortizar(mes, importe, modo)
