"""Genera los datos inventados de la demo. Siempre salen iguales porque la semilla es fija."""
import csv
import json
import random
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
random.seed(7)

# producto, proveedor, costo, precio, unidades por caja, venta semanal típica, semanas de cobertura en stock
CATALOGO = [
    ("Alimento perro adulto 15 kg", "Distribuidora Andina", 118.00, 164.90, 1, 4, 0.5),
    ("Alimento perro adulto 3 kg", "Distribuidora Andina", 31.50, 44.90, 1, 6, 1.0),
    ("Alimento cachorro 7 kg", "Distribuidora Andina", 74.00, 92.00, 1, 3, 3.0),
    ("Alimento gato adulto 3 kg", "Distribuidora Andina", 39.90, 52.90, 1, 5, 0.0),
    ("Alimento gato esterilizado 7 kg", "Distribuidora Andina", 96.00, 119.90, 1, 2, 1.5),
    ("Lata gato pollo 85 g", "Alimentos del Sur", 3.10, 4.90, 24, 20, 0.7),
    ("Lata gato atún 85 g", "Alimentos del Sur", 3.10, 4.90, 24, 14, 2.5),
    ("Snack dental perro", "Alimentos del Sur", 7.80, 12.90, 12, 5, 0.4),
    ("Snack galleta 500 g", "Alimentos del Sur", 9.20, 14.50, 6, 0.3, 0.0),
    ("Arena sanitaria 10 kg", "Higiene Total", 21.00, 32.90, 1, 7, 0.6),
    ("Shampoo avena 500 ml", "Higiene Total", 18.40, 29.90, 6, 1, 6.0),
    ("Toallitas húmedas x 80", "Higiene Total", 8.90, 14.90, 12, 2, 1.0),
    ("Pipeta antipulgas 10-20 kg", "Salud Animal Demo", 24.00, 38.90, 3, 5, 0.3),
    ("Pastilla antiparasitaria", "Salud Animal Demo", 5.60, 9.90, 10, 8, 0.5),
    ("Suplemento articular x 30", "Salud Animal Demo", 46.00, 69.90, 1, 1, 0.0),
    ("Collar isabelino M", "Accesorios Lima Demo", 11.00, 19.90, 1, 0.3, 0.0),
    ("Correa nylon 1.2 m", "Accesorios Lima Demo", 9.50, 18.90, 1, 0.8, 5.0),
    ("Juguete mordedor", "Accesorios Lima Demo", 6.30, 13.90, 6, 0.1, 0.0),
]


def ventas_semanales(ritmo):
    if ritmo < 1:
        return [1 if random.random() < ritmo else 0 for _ in range(12)]
    return [max(0, round(random.gauss(ritmo, ritmo * 0.35))) for _ in range(12)]


def guardar(nombre, columnas, filas):
    with open(RAIZ / "datos" / nombre, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(columnas)
        w.writerows(filas)


def main():
    (RAIZ / "datos").mkdir(exist_ok=True)

    productos = []
    for i, (nombre, prov, costo, precio, caja, ritmo, cobertura) in enumerate(CATALOGO, 1):
        productos.append([f"P{i:03}", nombre, prov, round(ritmo * cobertura), f"{costo:.2f}", f"{precio:.2f}",
                          caja, *ventas_semanales(ritmo)])
    productos[14][3] = -1  # un stock negativo, como los que aparecen en un sistema real
    guardar("productos.csv", ["codigo", "producto", "proveedor", "stock", "costo", "precio", "unid_caja",
                              *[f"s{i}" for i in range(1, 13)]], productos)

    guardar("competencia.csv", ["codigo", "tienda", "precio"], [
        ["P001", "Tienda X", "162.00"], ["P001", "Tienda Y", "169.90"],
        ["P003", "Tienda X", "91.90"], ["P003", "Tienda Y", "94.00"],
        ["P004", "Tienda X", "56.90"], ["P004", "Tienda Y", "58.50"],
        ["P005", "Tienda X", "119.90"], ["P005", "Tienda Y", "124.90"],
        ["P013", "Tienda X", "34.90"], ["P013", "Tienda Y", "36.50"],
    ])

    guardar("piezas.csv", ["id", "pieza", "codigo", "precio", "desde", "hasta", "veces"], [
        ["R01", "Verano sin pulgas: pipeta 10-20 kg", "P013", "38.90", "2027-01-01", "2027-01-31", 3],
        ["R02", "Primer mes en casa: alimento cachorro", "P003", "92.00", "2027-01-04", "2027-01-08", 3],
        ["R03", "Gato feliz: alimento 3 kg", "P004", "52.90", "2027-01-01", "2027-01-20", 2],
        ["R04", "Promo de Navidad", "", "", "2026-12-15", "2027-01-01", 2],
        ["R05", "Baño fresco: shampoo de avena", "P011", "27.90", "2027-01-01", "2027-01-31", 2],
        ["R06", "Consejo: agua fresca todo el día", "", "", "2027-01-01", "2027-02-28", 4],
        ["R07", "Lata de atún para gato", "P007", "4.90", "2027-01-04", "2027-01-06", 2],
        ["R08", "Paseo seguro: correa de nylon", "P017", "18.90", "2027-01-06", "2027-01-10", 2],
        ["R09", "Especial de febrero para gatos", "", "", "2027-02-15", "2027-02-20", 1],
        ["R10", "Arena sanitaria 10 kg", "P010", "32.90", "2027-01-08", "2027-01-10", 3],
        ["R11", "Humor: el perro que huye del baño", "", "", "2027-01-01", "2027-01-31", 1],
    ])

    ventas, pagos, minuto = [], [], 9 * 60 + 5
    for i in range(1, 25):
        minuto += random.randint(8, 32)
        monto = round(random.choice([9.9, 14.9, 29.9, 38.9, 44.9, 52.9, 92.0, 119.9]) * random.choice([1, 1, 2]), 2)
        ventas.append([f"V{i:03}", minuto, monto])
        pagos.append([minuto + random.randint(0, 3), monto])
    pagos[16][1] = 28.90           # monto mal digitado: 28.90 en lugar de 29.80
    del pagos[9]                   # venta marcada como pagada sin que entrara el dinero
    pagos.append([20 * 60 + 40, 25.00])  # pago que nadie registró en caja
    pagos.sort()

    def hora(m):
        return f"{m // 60:02}:{m % 60:02}"

    guardar("ventas_caja.csv", ["id", "hora", "monto"], [[v, hora(m), f"{x:.2f}"] for v, m, x in ventas])
    guardar("pagos_billetera.csv", ["id", "hora", "monto"],
            [[f"Y{i:03}", hora(m), f"{x:.2f}"] for i, (m, x) in enumerate(pagos, 1)])

    # La página usa los mismos datos, incluidos en un .js para que abra con doble clic.
    textos = {n: (RAIZ / "datos" / f"{n}.csv").read_text(encoding="utf-8")
              for n in ("productos", "competencia", "piezas", "ventas_caja", "pagos_billetera")}
    (RAIZ / "web").mkdir(exist_ok=True)
    (RAIZ / "web" / "datos_demo.js").write_text(
        "// Generado por crear_datos.py. Datos inventados.\nconst DATOS_DEMO = "
        + json.dumps(textos, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8", newline="\n")
    print("Datos de ejemplo creados.")


if __name__ == "__main__":
    main()
