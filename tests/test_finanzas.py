import csv
from decimal import Decimal

import pytest

from riesgo_utils import prestamo
from riesgo_utils.exportacion import exportar_cuadro_csv
from riesgo_utils.finanzas import cuota, tae_sin_comision


@pytest.fixture
def cuadro() -> list[prestamo.Cuota] | None:
    return prestamo.Prestamo(Decimal(10000), Decimal(6), 12).cuadro()


@pytest.fixture
def cuadro_tot() -> list[prestamo.Cuota] | None:
    return prestamo.Prestamo(Decimal(10000), Decimal(12), 12).cuadro()


def test_cuota_sistema_frances() -> None:
    assert cuota(Decimal(10000), Decimal("0.005"), 12) == Decimal("860.66")


def test_cuota_cero_meses_falla_value() -> None:
    with pytest.raises(ValueError):
        cuota(10000, 3.5, 0)


def test_prestamo_cero_meses_falla_value() -> None:
    with pytest.raises(ValueError):
        prestamo.Prestamo(Decimal(10000), Decimal("3.5"), 0)


def test_cuota_sin_intereses() -> None:
    assert cuota(Decimal(12000), Decimal(0), 12) == pytest.approx(1000)


def test_cuota_capital_negativo_value() -> None:
    with pytest.raises(ValueError):
        cuota(-10000, 0, 12)


def test_cuota_tasa_negativa_value() -> None:
    with pytest.raises(ValueError):
        cuota(10000, -1, 12)


def test_prestamo_capital_negativo_value() -> None:
    with pytest.raises(ValueError):
        prestamo.Prestamo(-10000, 0, 12)


def test_prestamo_cuota_negativa_value() -> None:
    with pytest.raises(ValueError):
        prestamo.Prestamo(10000, -1, 12)


def test_extra_amortizacion_tiempo_con_importe_mayor_pendiente() -> None:
    with pytest.raises(ValueError):
        prestamo.Prestamo(Decimal(10000), Decimal(6), 48).amortizar(
            25, Decimal(90000), "tiempo"
        )


def test_extra_amortizacion_cuota_con_importe_mayor_pendiente() -> None:
    with pytest.raises(ValueError):
        prestamo.Prestamo(Decimal(10000), Decimal(6), 48).amortizar(
            25, Decimal(90000), "cuota"
        )


def test_tae_sin_comisiones() -> None:
    assert tae_sin_comision(6) == pytest.approx(6.17, abs=0.01)


def test_numero_de_filas_cuadro(cuadro) -> None:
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


def intereses_pagados(cuadro):
    return sum(fila.interes_mes for fila in cuadro)


def test_amortizacion_ahorro_intereses_modo_cuota() -> None:
    prest = prestamo.Prestamo(Decimal(10000), Decimal(6), 12)
    ahorro = intereses_pagados(prest.cuadro()) - intereses_pagados(
        prest.amortizar(6, Decimal(2000), "cuota")
    )
    assert ahorro == Decimal("35.15")


def test_amortizacion_ahorro_intereses_modo_tiempo() -> None:
    prest = prestamo.Prestamo(Decimal(10000), Decimal(6), 12)
    ahorro = intereses_pagados(prest.cuadro()) - intereses_pagados(
        prest.amortizar(6, Decimal(2000), "tiempo")
    )
    assert ahorro == Decimal("53.12")


def test_amortizacion_tiempo_ahorra_mas_que_cuota() -> None:
    prest = prestamo.Prestamo(Decimal(10000), Decimal(6), 48)
    cuota_test = intereses_pagados(prest.amortizar(12, Decimal(5000), "cuota"))
    tiempo_test = intereses_pagados(prest.amortizar(12, Decimal(5000), "tiempo"))
    assert tiempo_test < cuota_test < intereses_pagados(prest.cuadro())


def test_check_sin_intereses_no_hay_ahorro() -> None:
    prest = prestamo.Prestamo(Decimal(10000), Decimal(0), 12)
    assert intereses_pagados(prest.cuadro()) - intereses_pagados(
        prest.amortizar(6, Decimal(2000), "tiempo")
    ) == Decimal(0)


def test_csv_tmp_path(cuadro, tmp_path) -> None:
    carpeta = tmp_path / "data"
    fichero = exportar_cuadro_csv(cuadro, carpeta)
    assert carpeta.exists()  # se valida que la carpeta sea creada
    with open(fichero, newline="", encoding="utf-8-sig") as f:
        filas = list(csv.reader(f, delimiter=";"))
    assert filas[0] == [
        "Número",
        "Importe Mes",
        "Interés Mes",
        "Amortización Mes",
        "Capital Pendiente",
    ]
    assert filas[1][0] == "1"  # número de la primera cuota
    assert filas[-1][4] == "0,00"  #  valida importe pendiente a cero y separador  comas


def test_csv_sin_cuadro(tmp_path) -> None:
    carpeta = tmp_path / "data"
    with pytest.raises(ValueError):
        exportar_cuadro_csv(None, carpeta)


def test_funcion_intereses_totales_mes_prestamo() -> None:
    assert prestamo.Prestamo(
        Decimal(10000), Decimal(12), 12
    ).intereses_totales() == Decimal("661.86")


def test_funcion_amortizado_totales_mes_prestamo() -> None:
    assert prestamo.Prestamo(
        Decimal(10000), Decimal(12), 12
    ).amortizado_mes_total() == Decimal(10000)


def test_funcion_importe_pagado_totales_mes_prestamo() -> None:
    assert prestamo.Prestamo(
        Decimal(10000), Decimal(12), 12
    ).importe_mes_total() == Decimal("10661.86")
