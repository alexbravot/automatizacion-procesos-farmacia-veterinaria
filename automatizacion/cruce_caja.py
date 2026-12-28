"""Cruza las ventas registradas en caja con los pagos recibidos en la billetera digital."""
from .comun import DATOS, a_centimos, leer_csv, soles


def a_minutos(hora):
    h, m = hora.split(":")
    return int(h) * 60 + int(m)


def cargar(ruta):
    return [{"id": f["id"], "hora": f["hora"], "min": a_minutos(f["hora"]), "monto": a_centimos(f["monto"])}
            for f in leer_csv(ruta)]


def emparejar(ventas, pagos, condicion):
    """Une cada venta con el pago más cercano en hora que cumpla la condición, sin repetir ninguno."""
    pares = [(abs(v["min"] - p["min"]), i, j)
             for i, v in enumerate(ventas) for j, p in enumerate(pagos) if condicion(v, p)]
    usadas, usados, unidos = set(), set(), []
    for _, i, j in sorted(pares):
        if i not in usadas and j not in usados:
            usadas.add(i)
            usados.add(j)
            unidos.append((ventas[i], pagos[j]))
    return (unidos,
            [v for i, v in enumerate(ventas) if i not in usadas],
            [p for j, p in enumerate(pagos) if j not in usados])


def cruzar(ventas, pagos, ventana=60, ventana_error=10):
    """ventana: minutos de diferencia aceptados entre la venta y el pago del mismo monto."""
    ok, ventas, pagos = emparejar(
        ventas, pagos, lambda v, p: v["monto"] == p["monto"] and abs(v["min"] - p["min"]) <= ventana)
    # Lo que queda casi a la misma hora con otro monto suele ser un error al digitar.
    distintos, ventas, pagos = emparejar(
        ventas, pagos, lambda v, p: abs(v["min"] - p["min"]) <= ventana_error)
    return {"ok": ok, "monto_distinto": distintos, "venta_sin_pago": ventas, "pago_sin_venta": pagos}


def main():
    ventas, pagos = cargar(DATOS / "ventas_caja.csv"), cargar(DATOS / "pagos_billetera.csv")
    r = cruzar(ventas, pagos)
    print("CRUCE DE CAJA\n")
    print(f"  Caja: {soles(sum(v['monto'] for v in ventas))} · Billetera: {soles(sum(p['monto'] for p in pagos))}")
    print(f"  Coinciden: {len(r['ok'])} de {len(ventas)} ventas")
    for v, p in r["monto_distinto"]:
        print(f"  ⚠ Monto distinto: venta {v['id']} {soles(v['monto'])} y pago {p['id']} {soles(p['monto'])}")
    for v in r["venta_sin_pago"]:
        print(f"  ⚠ Venta sin pago: {v['id']} {v['hora']} {soles(v['monto'])}")
    for p in r["pago_sin_venta"]:
        print(f"  ⚠ Pago sin venta: {p['id']} {p['hora']} {soles(p['monto'])}")


if __name__ == "__main__":
    main()
