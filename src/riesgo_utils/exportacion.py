import csv
from pathlib import Path

from riesgo_utils.formato import format_importe


def exportar_cuadro_csv(in_cuadro, in_ruta):
    if in_cuadro is None:
        raise ValueError("Para exportar debe existir un cuadro calculado previo")
    cuadro = in_cuadro
    ruta = Path(in_ruta)
    ruta.mkdir(parents=True, exist_ok=True)
    fichero = ruta / "datos.csv"
    with open(fichero, "w", newline="", encoding="utf-8-sig") as archivo:
        writer = csv.writer(archivo, delimiter=";")
        writer.writerow(
            [
                "Número",
                "Importe Mes",
                "Interés Mes",
                "Amortización Mes",
                "Capital Pendiente",
            ]
        )
        for i in cuadro:
            writer.writerow(
                [
                    str(i.numero),
                    format_importe(i.importe_mes),
                    format_importe(i.interes_mes),
                    format_importe(i.amortizacion_mes),
                    format_importe(i.capital_pendiente),
                ]
            )
        return fichero
