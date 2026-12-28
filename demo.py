"""Ejecuta los cinco módulos con los datos inventados:  python demo.py"""
import sys

from automatizacion import alertas, cruce_caja, pedidos, precios, redes

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for modulo in (alertas, pedidos, precios, cruce_caja, redes):
        modulo.main()
        print("\n" + "-" * 70 + "\n")
