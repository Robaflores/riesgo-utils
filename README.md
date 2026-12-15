# riesgo-utils

Utilidades de cálculo financiero y riesgo de crédito en Python, sin dependencias externas.

## Qué incluye

| Módulo | Contenido |
|---|---|
| `riesgo_utils.finanzas` | `cuota` (sistema francés), `tae_sin_comision`, `redondeo_importe` (half-up a 2 decimales) |
| `riesgo_utils.prestamo` | Clase `Prestamo`: cuadro de amortización, amortización anticipada (reduciendo cuota o plazo), intereses y totales. Dataclass `Cuota` |
| `riesgo_utils.formato` | `format_importe` (`1234.5` → `1234,50`) y `format_euro` |
| `riesgo_utils.exportacion` | `exportar_cuadro_csv`: exporta el cuadro a `datos.csv` (separador `;`, UTF-8 con BOM, apto para Excel) |

El paquete no usa `print` ni `input`: es una librería pensada para ser usada desde otras aplicaciones.

## Instalación

Requiere Python 3.14 o superior.

Desde el repositorio, con [uv](https://docs.astral.sh/uv/):

```bash
git clone <url-del-repositorio>
cd riesgo-utils
uv sync
```

O como dependencia de otro proyecto:

```bash
uv add ../riesgo-utils        # ruta local
# o con pip:
pip install ../riesgo-utils
```

## Ejemplo

```python
from riesgo_utils.prestamo import Prestamo
from riesgo_utils.formato import format_euro
from riesgo_utils.exportacion import exportar_cuadro_csv

# Préstamo de 10.000 € al 5 % TIN a 12 meses
prestamo = Prestamo(capital=10000, tin=5, plazos=12)

cuadro = prestamo.cuadro()
print(cuadro[0])
# Cuota(numero=1, importe_mes=856.07, interes_mes=41.67,
#       amortizacion_mes=814.4, capital_pendiente=9185.6)

print(format_euro(prestamo.intereses_totales(cuadro)))  # 272,89 €
print(prestamo.total_pagado(cuadro))                    # 10272.89
print(prestamo.tae_sin_comisiones())                    # 5.116...

# Amortización anticipada de 2.000 € tras el mes 6, reduciendo la cuota
# (modo="tiempo" reduce el plazo manteniendo la cuota)
nuevo_cuadro = prestamo.amortizar(mes=6, importe=2000, modo="cuota")

# Exportar a CSV (crea la carpeta si no existe y devuelve la ruta del fichero)
fichero = exportar_cuadro_csv(nuevo_cuadro, "salida")   # salida/datos.csv
```

## Desarrollo

```bash
uv run python -m pytest
uv run python -m ruff check .
uv run python -m mypy
```
