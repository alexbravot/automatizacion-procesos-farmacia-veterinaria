"""Compara precios con la competencia y dice qué hacer con cada producto.

La idea central: si ya estamos al precio del mercado y el margen sigue bajo,
el problema no es el precio de venta, es el costo de compra.
"""
from .comun import DATOS, a_centimos, leer_csv, leer_productos, soles


def margen(precio, costo):
    return (precio - costo) / precio


def analizar(producto, precios_competencia, piso=0.26):
    precio, costo = producto["precio"], producto["costo"]
    actual = margen(precio, costo)
    mas_barato, mas_caro = min(precios_competencia), max(precios_competencia)
    propuesto = precio
    if precio > mas_caro:
        accion = "Revisar: somos los más caros"
    elif actual >= piso:
        accion = "Mantener"
    elif precio < mas_barato:
        # Se sube lo justo: hasta el piso de margen, sin pasar al competidor más barato.
        precio_piso = -(-costo * 100 // round((1 - piso) * 100))
        propuesto = min(precio_piso, mas_barato)
        accion = "Subir"
    else:
        accion = "Negociar el costo con el proveedor"
    return {"producto": producto["producto"], "precio": precio, "propuesto": propuesto,
            "margen": actual, "margen_nuevo": margen(propuesto, costo),
            "competencia_min": mas_barato, "competencia_max": mas_caro, "accion": accion}


def comparar(productos, filas_competencia, piso=0.26):
    por_codigo = {}
    for f in filas_competencia:
        por_codigo.setdefault(f["codigo"], []).append(a_centimos(f["precio"]))
    return [analizar(p, por_codigo[p["codigo"]], piso) for p in productos if p["codigo"] in por_codigo]


def main():
    print("PRECIOS FRENTE A LA COMPETENCIA · margen mínimo 26 %\n")
    for r in comparar(leer_productos(), leer_csv(DATOS / "competencia.csv")):
        rango = f"{soles(r['competencia_min'])} a {soles(r['competencia_max'])}"
        print(f"  {r['producto']}: {soles(r['precio'])} (margen {r['margen']:.1%}) · competencia {rango}")
        extra = f" a {soles(r['propuesto'])} (margen {r['margen_nuevo']:.1%})" if r["accion"] == "Subir" else ""
        print(f"     → {r['accion']}{extra}")


if __name__ == "__main__":
    main()
