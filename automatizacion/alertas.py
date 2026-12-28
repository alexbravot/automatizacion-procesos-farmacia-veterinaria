"""Avisa qué productos de buena rotación están por agotarse, antes de que falten."""
from .comun import leer_productos
from .pedidos import clasificar_abc, dias_de_stock


def por_agotarse(productos, dias_aviso=5):
    clases = clasificar_abc(productos)
    alertas = []
    for p in productos:
        semanas = sum(1 for v in p["ventas"] if v > 0)
        dias = dias_de_stock(p)
        if semanas >= 4 and clases[p["codigo"]] in "AB" and dias <= dias_aviso:
            alertas.append({**p, "clase": clases[p["codigo"]], "dias": dias})
    return sorted(alertas, key=lambda a: (a["clase"], a["dias"], a["codigo"]))


def main():
    alertas = por_agotarse(leer_productos())
    print(f"PRODUCTOS POR AGOTARSE: {len(alertas)}\n")
    for a in alertas:
        cuando = "AGOTADO" if a["stock"] <= 0 else f"queda para {a['dias']:.1f} días"
        print(f"  [{a['clase']}] {a['producto']}: {cuando} (stock {a['stock']})")


if __name__ == "__main__":
    main()
