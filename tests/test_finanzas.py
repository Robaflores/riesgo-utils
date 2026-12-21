from decimal import Decimal

import pytest

from riesgo_utils.finanzas import cuota, tae_sin_comision


def test_cuota_sistema_frances() -> None:
    assert cuota(Decimal(10000), Decimal("0.005"), 12) == Decimal("860.66")


def test_cuota_cero_meses_falla_value() -> None:
    with pytest.raises(ValueError):
        cuota(Decimal(10000), Decimal("3.5"), 0)


def test_cuota_sin_intereses() -> None:
    assert cuota(Decimal(12000), Decimal(0), 12) == pytest.approx(1000)


def test_cuota_capital_negativo_value() -> None:
    with pytest.raises(ValueError):
        cuota(Decimal(-10000), Decimal(0), 12)


def test_cuota_tasa_negativa_value() -> None:
    with pytest.raises(ValueError):
        cuota(Decimal(10000), Decimal(-1), 12)


def test_tae_sin_comisiones() -> None:
    assert tae_sin_comision(6) == pytest.approx(6.17, abs=0.01)
