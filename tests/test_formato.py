from decimal import Decimal

import pytest

from riesgo_utils import formato


@pytest.mark.parametrize(
    "importe,formateado",
    [
        pytest.param(Decimal("1234.5"), "1234,50", id="un decimal"),
        pytest.param(Decimal("-1234.5"), "-1234,50", id="un decimal negativo"),
        pytest.param(Decimal(0), "0,00", id="cero"),
        pytest.param(Decimal("1234.555"), "1234,56", id="3 decimales limite arriba"),
        pytest.param(Decimal("-1234.554"), "-1234,55", id="3 decimales limite abajo"),
        pytest.param(Decimal("0.005"), "0,01", id="0 y 3 decimales limite arriba"),
        pytest.param(Decimal("0.004"), "0,00", id="0 y 3 decimales limite abajo"),
        pytest.param(Decimal("-0.001"), "0,00", id="0 negativo límite abajo"),
        pytest.param(Decimal("1234567.891"), "1234567,89", id="sin separadores miles"),
        pytest.param(Decimal(1234), "1234,00", id="entero"),
    ],
)
def test_format_importes(importe: Decimal, formateado: str) -> None:
    assert formato.format_importe(importe) == formateado


def test_format_euro() -> None:
    assert formato.format_euro(Decimal("1234.5")) == "1234,50 €"
