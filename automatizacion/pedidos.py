"""Prepara el borrador del pedido a proveedores según la venta real y la caja disponible.

Reglas:
- Se vendió en 4 o más de las últimas 12 semanas: se repone hasta cubrir los días pedidos.
- Se vendió en 2 o 3 semanas: se pide el mínimo, y solo si ya no queda.
- Se vendió en 0 o 1 semana: no se pide.
- Se compra por caja completa y nunca se pasa del tope de caja.

Solo propone. Una persona revisa y aprueba antes de enviar.
"""
from .comun import SEMANAS, leer_productos, soles, techo

DIAS_HISTORIAL = SEMANAS * 7


def clasificar_abc(productos):
    """A = productos que suman el 80 % de la venta; B = hasta el 95 %; C = el resto."""
    valor = {p["codigo"]: sum(p["ventas"]) * p["precio"] for p in productos}
    total = sum(valor.values())
    clases, acumulado = {}, 0
    for codigo in sorted(valor, key=lambda c: (-valor[c], c)):
        if valor[codigo] > 0 and acumulado * 100 < 80 * total:
            clases[codigo] = "A"
        elif valor[codigo] > 0 and acumulado * 100 < 95 * total:
            clases[codigo] = "B"
        else:
            clases[codigo] = "C"
        acumulado += valor[codigo]
    return clases


def dias_de_stock(p):
    total = sum(p["ventas"])
    if total == 0:
        return None
    return max(p["stock"], 0) * DIAS_HISTORIAL / total


def cantidad_a_pedir(p, dias):
    """Devuelve (unidades, motivo)."""
    semanas = sum(1 for v in p["ventas"] if v > 0)
    stock = max(p["stock"], 0)
    if semanas >= 4:
        objetivo = techo(sum(p["ventas"]) * dias, DIAS_HISTORIAL)
        if stock >= objetivo:
            return 0, "Alcanza el stock"
        return techo(objetivo - stock, p["caja"]) * p["caja"], f"Vendió en {semanas} de 12 semanas"
    if semanas >= 2:
        if stock > 0:
            return 0, "Rota poco y todavía queda"
        return p["caja"], f"Rota poco ({semanas} de 12 semanas) y está en 0"
    return 0, "Casi no se vende"


def armar_pedido(productos, tope, dias):
    """tope en céntimos. Devuelve lo que se pide, lo que no entró en caja y lo que no hace falta."""
    clases = clasificar_abc(productos)
    candidatos, sin_pedir = [], []
    for p in productos:
        cantidad, motivo = cantidad_a_pedir(p, dias)
        if p["stock"] < 0:
            motivo += " · stock negativo: contar"
        fila = {**p, "clase": clases[p["codigo"]], "cantidad": cantidad, "motivo": motivo,
                "importe": cantidad * p["costo"], "dias": dias_de_stock(p)}
        (candidatos if cantidad else sin_pedir).append(fila)

    # Primero lo que más vende (A, B, C) y, dentro de eso, lo que se acaba antes.
    candidatos.sort(key=lambda f: (f["clase"], f["dias"], f["codigo"]))
    pedido, postergado, gastado = [], [], 0
    for fila in candidatos:
        if gastado + fila["importe"] <= tope:
            pedido.append(fila)
            gastado += fila["importe"]
        else:
            postergado.append(fila)
    return {"pedido": pedido, "postergado": postergado, "sin_pedir": sin_pedir, "total": gastado}


def mensaje_proveedor(proveedor, filas):
    lineas = [f"Hola, este es el pedido para {proveedor}:", ""]
    for f in filas:
        if f["caja"] > 1:
            lineas.append(f"• {f['producto']}: {f['cantidad'] // f['caja']} caja(s) x {f['caja']}")
        else:
            lineas.append(f"• {f['producto']}: {f['cantidad']} unid.")
    return "\n".join(lineas + ["", "¿Me confirmas stock y fecha de entrega? Gracias."])


def main(tope=180000, dias=14):
    r = armar_pedido(leer_productos(), tope, dias)
    print(f"BORRADOR DE PEDIDO · cubre {dias} días · tope {soles(tope)}\n")
    for proveedor in sorted({f["proveedor"] for f in r["pedido"]}):
        filas = [f for f in r["pedido"] if f["proveedor"] == proveedor]
        print(f"{proveedor} — {soles(sum(f['importe'] for f in filas))}")
        for f in filas:
            print(f"  [{f['clase']}] {f['producto']}: {f['cantidad']} unid. ({f['motivo']})")
    print(f"\nTotal: {soles(r['total'])} de {soles(tope)}")
    if r["postergado"]:
        print("No entró en la caja: " + ", ".join(f["producto"] for f in r["postergado"]))
    print("Pendiente de aprobación. No se envió nada.")


if __name__ == "__main__":
    main()
