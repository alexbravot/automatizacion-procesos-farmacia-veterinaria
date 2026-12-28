"""Arma el calendario semanal de publicaciones y separa las piezas que no deben salir.

Reglas:
- No sale una pieza vencida, una que todavía no empieza, ni una de un producto agotado.
- El precio de la pieza tiene que ser el mismo que cobra la caja.
- Hay un máximo de publicaciones por día y una pieza no se repite el mismo día.
- Primero se acomoda lo que vence antes, y siempre en el día menos cargado.

Solo propone. Una persona aprueba cada pieza antes de programarla. Este módulo no se conecta a Meta.
"""
from datetime import date, timedelta

from .comun import DATOS, a_centimos, leer_csv, leer_productos

HORAS = ["10:00", "13:00", "16:00", "19:00"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


def leer_piezas(ruta=DATOS / "piezas.csv"):
    return [{
        "id": f["id"], "pieza": f["pieza"], "codigo": f["codigo"],
        "precio": a_centimos(f["precio"]) if f["precio"] else None,
        "desde": date.fromisoformat(f["desde"]), "hasta": date.fromisoformat(f["hasta"]),
        "veces": int(f["veces"]),
    } for f in leer_csv(ruta)]


def motivo_para_no_publicar(pieza, productos, inicio, fin):
    """Devuelve el motivo, o None si la pieza puede salir. productos: diccionario por código."""
    if pieza["hasta"] < inicio:
        return "Vencida: retirar"
    if pieza["desde"] > fin:
        return "Todavía no empieza"
    if not pieza["codigo"]:
        return None
    producto = productos.get(pieza["codigo"])
    if producto is None:
        return "El producto no está en la lista"
    if producto["stock"] <= 0:
        return "Producto agotado"
    if pieza["precio"] is not None and pieza["precio"] != producto["precio"]:
        return "El precio no coincide con el de caja"
    return None


def planificar(piezas, productos, inicio, maximo=4):
    por_codigo = {p["codigo"]: p for p in productos}
    fechas = [inicio + timedelta(days=i) for i in range(7)]
    dias = {f: [] for f in fechas}
    fuera, incompletas = [], []

    for p in sorted(piezas, key=lambda x: (x["hasta"], x["id"])):
        motivo = motivo_para_no_publicar(p, por_codigo, fechas[0], fechas[-1])
        if motivo:
            fuera.append((p, motivo))
            continue
        libres = [f for f in fechas if p["desde"] <= f <= p["hasta"] and len(dias[f]) < maximo]
        elegidos = sorted(libres, key=lambda f: (len(dias[f]), f))[:p["veces"]]
        for f in elegidos:
            dias[f].append(p)
        if len(elegidos) < p["veces"]:
            incompletas.append((p, len(elegidos)))

    calendario = [(f, HORAS[i], p) for f in fechas for i, p in enumerate(dias[f])]
    return {"calendario": calendario, "fuera": fuera, "incompletas": incompletas}


def main(inicio=date(2027, 1, 4)):
    r = planificar(leer_piezas(), leer_productos(), inicio)
    print(f"CALENDARIO DE REDES · semana del {inicio:%d/%m/%Y}\n")
    for fecha, hora, p in r["calendario"]:
        print(f"  {DIAS[fecha.weekday()]} {fecha:%d/%m} {hora}  {p['pieza']}")
    print("\nNo se publican:")
    for p, motivo in r["fuera"]:
        print(f"  {p['pieza']}: {motivo}")
    for p, puestas in r["incompletas"]:
        print(f"  {p['pieza']}: solo entraron {puestas} de {p['veces']}")
    print("Pendiente de aprobación. No se programó nada.")


if __name__ == "__main__":
    main()
