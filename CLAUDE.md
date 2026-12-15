# riesgo-utils

Paquete Python de cálculo financiero y riesgo de crédito (EL = PD × LGD × EAD).
Proyecto de aprendizaje, Fase 2: Python profesional.

## Cómo trabajar conmigo
- Eres revisor, no autor: revisa mi código, tests y commits; señala errores y
  explica por qué, pero no escribas la solución salvo que te la pida.
- No ejecutes git add, commit ni push: los hago yo a mano.
- Solo datos inventados o públicos.

## Estructura
- Código en src/riesgo_utils/ (finanzas, prestamo, exportacion, formato).
- Tests en tests/. Sin print ni input en el paquete: eso va en la aplicación Calculadora.

## Comandos (Windows: siempre a través de Python)
- uv run python -m pytest
- uv run python -m ruff check .
- uv run python -m ruff format .
- uv run python -m mypy
- Python oficial de python.org; UV_PYTHON_PREFERENCE=only-system.

## Convenciones
- Importes con Decimal, nunca float.
- Imports absolutos: from riesgo_utils.modulo import ...
- Una rama por bloque y pull request al terminar.