from decimal import Decimal

from riesgo_utils import formato


def test_format_importe_con_decimales() -> None:
    assert formato.format_importe(Decimal("1234.5")) == "1234,50"


def test_format_importe_con_cero() -> None:
    assert formato.format_importe(Decimal(0)) == "0,00"


def test_format_importe_con_negativo() -> None:
    assert formato.format_importe(Decimal("-1234.5")) == "-1234,50"


def test_format_importe_redondeo_más_decimales() -> None:
    assert formato.format_importe(Decimal("1234.555")) == "1234,56"


def test_format_importe_redondeo_más_decimales_negativos() -> None:
    assert formato.format_importe(Decimal("-1234.555")) == "-1234,56"


def test_format_euro() -> None:
    assert formato.format_euro(Decimal("1234.5")) == "1234,50 €"
