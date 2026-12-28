"""Lectura de archivos y manejo de dinero, compartido por todos los módulos."""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
SEMANAS = 12


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def a_centimos(texto):
    """El dinero se maneja en céntimos enteros para que las sumas cuadren exacto."""
    return round(float(str(texto).replace(",", ".")) * 100)


def soles(centimos):
    return f"S/ {centimos / 100:,.2f}"


def techo(a, b):
    """División entera redondeada hacia arriba."""
    return -(-a // b)


def leer_productos(ruta=DATOS / "productos.csv"):
    productos = []
    for f in leer_csv(ruta):
        productos.append({
            "codigo": f["codigo"],
            "producto": f["producto"],
            "proveedor": f["proveedor"],
            "stock": int(f["stock"]),
            "costo": a_centimos(f["costo"]),
            "precio": a_centimos(f["precio"]),
            "caja": max(1, int(f["unid_caja"])),
            "ventas": [int(f[f"s{i}"]) for i in range(1, SEMANAS + 1)],
        })
    return productos
