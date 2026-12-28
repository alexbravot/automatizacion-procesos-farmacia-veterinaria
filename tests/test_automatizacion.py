"""Pruebas de las reglas:  python -m unittest discover tests"""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from automatizacion.alertas import por_agotarse
from automatizacion.comun import leer_productos
from automatizacion.cruce_caja import cruzar
from automatizacion.pedidos import armar_pedido, cantidad_a_pedir, mensaje_proveedor
from automatizacion.precios import analizar
from automatizacion.redes import planificar


def producto(**cambios):
    base = {"codigo": "X1", "producto": "Prueba", "proveedor": "Prov", "stock": 0,
            "costo": 1000, "precio": 2000, "caja": 1, "ventas": [1] * 12}
    return {**base, **cambios}


def mov(id_, minuto, monto):
    return {"id": id_, "hora": f"{minuto // 60:02}:{minuto % 60:02}", "min": minuto, "monto": monto}


class Pedidos(unittest.TestCase):
    def test_repone_lo_que_se_mueve(self):
        self.assertEqual(cantidad_a_pedir(producto(), 14)[0], 2)

    def test_no_pide_si_alcanza(self):
        self.assertEqual(cantidad_a_pedir(producto(stock=2), 14)[0], 0)

    def test_rota_poco_solo_si_esta_en_cero(self):
        pocas = [1, 1] + [0] * 10
        self.assertEqual(cantidad_a_pedir(producto(ventas=pocas), 14)[0], 1)
        self.assertEqual(cantidad_a_pedir(producto(ventas=pocas, stock=1), 14)[0], 0)

    def test_una_sola_venta_no_se_repone(self):
        self.assertEqual(cantidad_a_pedir(producto(ventas=[9] + [0] * 11), 14)[0], 0)

    def test_redondea_a_caja_completa(self):
        self.assertEqual(cantidad_a_pedir(producto(caja=12), 14)[0], 12)

    def test_stock_negativo_cuenta_como_cero_y_se_avisa(self):
        r = armar_pedido([producto(stock=-5)], 100000, 14)
        self.assertEqual(r["pedido"][0]["cantidad"], 2)
        self.assertIn("contar", r["pedido"][0]["motivo"])

    def test_nunca_pasa_el_tope(self):
        for tope in (0, 50000, 120000, 250000, 10**9):
            r = armar_pedido(leer_productos(), tope, 14)
            self.assertLessEqual(r["total"], tope)
            self.assertEqual(r["total"], sum(f["importe"] for f in r["pedido"]))

    def test_con_poca_caja_gana_lo_que_mas_vende(self):
        estrella = producto(codigo="A", ventas=[10] * 12, costo=100)
        lento = producto(codigo="B", ventas=[1] * 4 + [0] * 8, costo=100)
        r = armar_pedido([lento, estrella], 2000, 14)
        self.assertEqual([f["codigo"] for f in r["pedido"]], ["A"])
        self.assertEqual([f["codigo"] for f in r["postergado"]], ["B"])

    def test_mensaje_en_cajas(self):
        self.assertIn("2 caja(s) x 12", mensaje_proveedor("Prov", [producto(caja=12, cantidad=24)]))


class Alertas(unittest.TestCase):
    def test_avisa_solo_lo_que_rota_y_falta(self):
        productos = [producto(codigo="A"), producto(codigo="B", stock=50),
                     producto(codigo="C", ventas=[1] + [0] * 11)]
        self.assertEqual([a["codigo"] for a in por_agotarse(productos)], ["A"])


class Precios(unittest.TestCase):
    def test_sube_sin_pasar_al_mas_barato(self):
        r = analizar(producto(precio=1200), [1300, 1500])
        self.assertEqual((r["accion"], r["propuesto"]), ("Subir", 1300))

    def test_sube_solo_hasta_el_piso(self):
        r = analizar(producto(precio=1200), [2000, 2100])
        self.assertEqual(r["propuesto"], 1352)
        self.assertGreaterEqual(r["margen_nuevo"], 0.26)

    def test_a_precio_de_mercado_el_problema_es_el_costo(self):
        self.assertIn("costo", analizar(producto(precio=1300), [1300, 1400])["accion"])

    def test_avisa_si_somos_los_mas_caros(self):
        self.assertIn("más caros", analizar(producto(precio=2000), [1500, 1600])["accion"])


class CruceDeCaja(unittest.TestCase):
    def test_une_montos_iguales_sin_repetir_pagos(self):
        r = cruzar([mov("V1", 600, 500), mov("V2", 700, 500)], [mov("Y1", 601, 500)])
        self.assertEqual([(v["id"], p["id"]) for v, p in r["ok"]], [("V1", "Y1")])
        self.assertEqual([v["id"] for v in r["venta_sin_pago"]], ["V2"])

    def test_detecta_monto_distinto(self):
        r = cruzar([mov("V1", 600, 9200)], [mov("Y1", 602, 19200)])
        self.assertEqual(len(r["monto_distinto"]), 1)

    def test_pago_sin_venta(self):
        r = cruzar([], [mov("Y1", 600, 500)])
        self.assertEqual(len(r["pago_sin_venta"]), 1)


class Redes(unittest.TestCase):
    LUNES = date(2027, 1, 4)

    def pieza(self, **cambios):
        base = {"id": "R1", "pieza": "Prueba", "codigo": "X1", "precio": 2000,
                "desde": date(2027, 1, 1), "hasta": date(2027, 1, 31), "veces": 1}
        return {**base, **cambios}

    def motivos(self, pieza, **prod):
        r = planificar([pieza], [producto(**{"stock": 5, **prod})], self.LUNES)
        return [m for _, m in r["fuera"]]

    def test_no_publica_lo_que_no_debe_salir(self):
        self.assertEqual(self.motivos(self.pieza()), [])
        self.assertIn("Vencida", self.motivos(self.pieza(hasta=date(2027, 1, 3)))[0])
        self.assertIn("no empieza", self.motivos(self.pieza(desde=date(2027, 1, 11)))[0])
        self.assertIn("agotado", self.motivos(self.pieza(), stock=0)[0])
        self.assertIn("precio", self.motivos(self.pieza(precio=1900))[0])
        self.assertIn("no está", self.motivos(self.pieza(codigo="ZZ"))[0])

    def test_respeta_el_maximo_y_no_repite_en_el_dia(self):
        piezas = [self.pieza(id=f"R{i}", veces=7) for i in range(6)]
        r = planificar(piezas, [producto(stock=5)], self.LUNES, 4)
        self.assertEqual(len(r["calendario"]), 28)
        self.assertEqual(len({(f, p["id"]) for f, _, p in r["calendario"]}), 28)
        self.assertEqual([p["id"] for p, _ in r["incompletas"]], ["R4", "R5"])

    def test_solo_usa_dias_dentro_de_la_vigencia(self):
        r = planificar([self.pieza(hasta=date(2027, 1, 5), veces=4)], [producto(stock=5)], self.LUNES)
        self.assertEqual([f.day for f, _, _ in r["calendario"]], [4, 5])
        self.assertEqual(r["incompletas"][0][1], 2)


if __name__ == "__main__":
    unittest.main()
