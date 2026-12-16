import csv

import pytest

from riesgo_utils import prestamo
from riesgo_utils.exportacion import exportar_cuadro_csv
from riesgo_utils.finanzas import cuota, tae_sin_comision


@pytest.fixture
def cuadro():
    return prestamo.Prestamo(10000, 6, 12).cuadro()


def cuadro_tot():
    return prestamo.Prestamo(10000, 12, 12).cuadro()


def test_cuota_sistema_frances():
    assert cuota(10000, 0.005, 12) == pytest.approx(860.66, abs=0.01)


def test_cuota_cero_meses_falla_value():
    with pytest.raises(ValueError):
        cuota(10000, 3.5, 0)


def test_prestamo_cero_meses_falla_value():
    with pytest.raises(ValueError):
        prestamo.Prestamo(10000, 3.5, 0)


def test_cuota_sin_intereses():
    assert cuota(12000, 0, 12) == pytest.approx(1000)


def test_cuota_capital_negativo_value():
    with pytest.raises(ValueError):
        cuota(-10000, 0, 12)


def test_cuota_tasa_negativa_value():
    with pytest.raises(ValueError):
        cuota(10000, -1, 12)


def test_prestamo_capital_negativo_value():
    with pytest.raises(ValueError):
        prestamo.Prestamo(-10000, 0, 12)


def test_prestamo_cuota_negativa_value():
    with pytest.raises(ValueError):
        prestamo.Prestamo(10000, -1, 12)


def test_extra_amortizacion_tiempo_con_importe_mayor_pendiente():
    with pytest.raises(ValueError):
        prestamo.Prestamo(10000, 6, 48).amortizar(25, 90000, "tiempo")


def test_extra_amortizacion_cuota_con_importe_mayor_pendiente():
    with pytest.raises(ValueError):
        prestamo.Prestamo(10000, 6, 48).amortizar(25, 90000, "cuota")


def test_tae_sin_comisiones():
    assert tae_sin_comision(6) == pytest.approx(6.17, abs=0.01)


def test_numero_de_filas_cuadro(cuadro):
    assert len(cuadro) == 12


def test_intereses_primera_fila_cuadro(cuadro):
    # 10.000 * 0,005 = 50,00 €
    assert cuadro[0].interes_mes == pytest.approx(50.00, abs=0.01)


def test_pendiente_final_cero_cuadro(cuadro):
    assert cuadro[-1].capital_pendiente == pytest.approx(0, abs=0.05)


def test_suma_amortizaciones_igual_capital_cuadro(cuadro):
    assert sum(row.amortizacion_mes for row in cuadro) == pytest.approx(10000, abs=0.05)


def test_suma_cuotas_capital_mas_intereses_cuadro(cuadro):
    # 10.000 + 327,97 = 10.327,97 €
    assert sum(row.importe_mes for row in cuadro) == pytest.approx(10327.97, abs=0.05)


def test_cada_fila_cuota_igual_interes_mas_amortizacion_cuadro(cuadro):
    for fila in cuadro:
        assert fila.importe_mes == pytest.approx(
            fila.amortizacion_mes + fila.interes_mes
        )


def intereses_pagados(cuadro):
    return sum(fila.interes_mes for fila in cuadro)


def test_amortizacion_ahorro_intereses_modo_cuota():
    prest = prestamo.Prestamo(10000, 6, 12)
    ahorro = intereses_pagados(prest.cuadro()) - intereses_pagados(
        prest.amortizar(6, 2000, "cuota")
    )
    assert ahorro == pytest.approx(35.15, abs=0.05)


def test_amortizacion_ahorro_intereses_modo_tiempo():
    prest = prestamo.Prestamo(10000, 6, 12)
    ahorro = intereses_pagados(prest.cuadro()) - intereses_pagados(
        prest.amortizar(6, 2000, "tiempo")
    )
    assert ahorro == pytest.approx(53.13, abs=0.05)


def test_amortizacion_tiempo_ahorra_mas_que_cuota():
    prest = prestamo.Prestamo(10000, 6, 48)
    cuota_test = intereses_pagados(prest.amortizar(12, 5000, "cuota"))
    tiempo_test = intereses_pagados(prest.amortizar(12, 5000, "tiempo"))
    assert tiempo_test < cuota_test < intereses_pagados(prest.cuadro())


def test_check_sin_intereses_no_hay_ahorro():
    prest = prestamo.Prestamo(10000, 0, 12)
    assert intereses_pagados(prest.cuadro()) - intereses_pagados(
        prest.amortizar(6, 2000, "tiempo")
    ) == pytest.approx(0)


def test_csv_tmp_path(cuadro, tmp_path):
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


def test_csv_sin_cuadro(tmp_path):
    carpeta = tmp_path / "data"
    with pytest.raises(ValueError):
        exportar_cuadro_csv(None, carpeta)


def test_funcion_intereses_totales_mes_prestamo():
    assert prestamo.Prestamo(10000, 12, 12).intereses_totales() == pytest.approx(
        661.86, abs=0.01
    )


def test_funcion_amortizado_totales_mes_prestamo():
    assert prestamo.Prestamo(10000, 12, 12).amortizado_mes_total() == pytest.approx(
        10000, abs=0.01
    )


def test_funcion_importe_pagado_totales_mes_prestamo():
    assert prestamo.Prestamo(10000, 12, 12).importe_mes_total() == pytest.approx(
        10661, 86, abs=0.01
    )
