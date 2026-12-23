import csv

import pytest

from riesgo_utils.exportacion import exportar_cuadro_csv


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
    with pytest.raises(ValueError,match="debe existir"):
        exportar_cuadro_csv(None, carpeta)
