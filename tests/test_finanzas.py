from decimal import Decimal

import pytest

from riesgo_utils.finanzas import cuota, tae_sin_comision


@pytest.mark.parametrize(
    "capital, tasa_mensual, tiempo_meses, esperado",
    [
        pytest.param(
            Decimal(10000), Decimal("0.005"), 12, Decimal("860.66"), id="sist.frances"
        ),
        pytest.param(Decimal(12000), Decimal(0), 12, Decimal(1000), id="0 interes"),
    ],
)
def test_cuota_esperado(
    capital: Decimal, tasa_mensual: Decimal, tiempo_meses: int, esperado: Decimal
) -> None:
    assert cuota(capital, tasa_mensual, tiempo_meses) == esperado


@pytest.mark.parametrize(
    "capital, tasa_mensual, tiempo_meses, mensaje",
    [
        pytest.param(Decimal(10000), Decimal("0.005"), 0, "tiempo", id="0 meses"),
        pytest.param(Decimal(-12000), Decimal(0), 12, "capital", id="capital negativo"),
        pytest.param(
            Decimal(10000), Decimal("0.005"), -1, "tiempo", id="meses negativo"
        ),
        pytest.param(Decimal(12000), Decimal(-1), 12, "tasa", id="tasa negativa"),
        pytest.param(Decimal(0), Decimal(1), 12, "capital", id="capital cero"),
    ],
)
def test_cuota_errores(
    capital: Decimal, tasa_mensual: Decimal, tiempo_meses: int, mensaje: str
) -> None:
    with pytest.raises(ValueError, match=mensaje):
        cuota(capital, tasa_mensual, tiempo_meses)


def test_tae_sin_comisiones() -> None:
    assert tae_sin_comision(6) == Decimal("6.17")
