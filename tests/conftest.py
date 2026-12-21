# tests/conftest.py
from decimal import Decimal

import pytest

from riesgo_utils.prestamo import Cuota, Prestamo


@pytest.fixture
def prestamo_base() -> Prestamo:
    return Prestamo(Decimal(10000), Decimal(6), 12)


@pytest.fixture
def prestamo_base48() -> Prestamo:
    return Prestamo(Decimal(10000), Decimal(6), 48)


@pytest.fixture
def prestamo_base_tot() -> Prestamo:
    return Prestamo(Decimal(10000), Decimal(12), 12)


@pytest.fixture
def cuadro(prestamo_base: Prestamo) -> list[Cuota]:
    return prestamo_base.cuadro()
