# Automatización de procesos para una farmacia veterinaria

Demo del sistema que diseñé para una farmacia veterinaria y tienda de mascotas en Lima. Convierte tareas que se repetían a diario en herramientas que cualquier persona del equipo puede usar.

**[Probar la demo en línea](https://alexbravot.github.io/automatizacion-procesos-farmacia-veterinaria/)**. No hay que instalar nada. Si descargas el proyecto, también puedes abrir `index.html` con doble clic.

![Pantalla del pedido con datos inventados](docs/captura.jpg)

> Todo lo que hay aquí es inventado: productos, proveedores, precios y pagos. El sistema real es privado, y esta es una versión reducida, escrita para mostrar cómo funciona.

## El problema

Para hacer un pedido había que revisar el stock producto por producto, calcular cuánto pedir, ver si alcanzaba el dinero y escribirle a cada proveedor. Lo mismo pasaba al comparar la caja con los pagos digitales, los precios con los de la competencia o las publicaciones de redes con lo que de verdad había en stock.

## Qué hace la demo

| Módulo | Qué resuelve |
|---|---|
| `pedidos.py` | Propone qué y cuánto pedir según la venta de 12 semanas, sin pasarse del dinero disponible |
| `alertas.py` | Avisa qué productos importantes están por agotarse |
| `precios.py` | Compara con la competencia y distingue si conviene subir el precio o negociar el costo |
| `cruce_caja.py` | Encuentra ventas sin pago, pagos sin venta y montos mal digitados |
| `redes.py` | Arma el calendario semanal de publicaciones y saca las piezas vencidas, de productos agotados o con un precio que ya cambió |

Los cinco están en la página web, que acepta tus propios archivos CSV. La pestaña Redes es una simulación: no se conecta a Facebook ni a Instagram. En el sistema real, un agente prepara las piezas y, después de la aprobación, programa las historias en Meta desde el navegador.

## Cómo funciona

```mermaid
flowchart LR
    A[Sistema de ventas<br>solo lectura] --> B[Scripts en Python<br>calculan con reglas fijas]
    C[Caja y pagos] --> B
    D[Precios de la competencia] --> B
    P[Piezas para redes] --> B
    B --> E[Agentes de IA<br>revisan y redactan]
    E --> F{Aprueba<br>una persona}
    F -- sí --> G[Pedido, precio o publicación]
    F -- no --> H[La corrección<br>se vuelve regla]
    H --> E
```

- **Los números los calculan los scripts, no la IA.** Así el resultado se puede repetir y probar.
- **La IA lee, ordena y redacta.** También detecta lo que no encaja y pregunta.
- **Nada sale sin aprobación.** En la página, el mensaje para el proveedor se habilita al marcar que revisaste el pedido.

Más detalle en [docs/agentes.md](docs/agentes.md).

## Resultados del sistema real

- 24 tareas programadas que se repiten cada día, semana o mes.
- 5 agentes con áreas separadas y más de 40 scripts.
- El tiempo entre el primer borrador del día y el último pedido enviado bajó de unas 10 h 38 min a 5 h 36 min, comparando dos lunes seguidos de diciembre de 2026. Es una sola comparación y falta medir más semanas.
- En esos mismos lunes, las correcciones que tuve que hacer pasaron de 10 a 13. El sistema ganó velocidad antes que precisión, y por eso cada corrección se anota y se convierte en regla.

## Ejecutarlo

Requiere Python 3.9 o superior, sin librerías adicionales.

```
python demo.py
python -m unittest discover tests
```

`python crear_datos.py` vuelve a generar los datos de ejemplo.

## Cómo lo construí

Usé Claude Code para escribir el código. Mi parte fue elegir qué automatizar, definir las reglas del negocio, decidir qué necesita aprobación, revisar los resultados y corregir los errores.
