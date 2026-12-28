# Cómo se organizan los agentes

El sistema real usa agentes de IA (Claude Code). Cada uno tiene un área, unas reglas escritas y un límite claro de lo que puede hacer solo.

| Agente | Qué hace | Qué necesita aprobación |
|---|---|---|
| Coordinación | Revisa cada tarde que las tareas del día se hayan cumplido y avisa lo que falta | Cambiar reglas |
| Compras | Prepara los borradores de pedido y alerta de productos por agotarse | Enviar un pedido a un proveedor |
| Contabilidad | Avisa las facturas por vencer, cruza la caja y revisa costos | Cambiar precios o stock en el sistema |
| Marketing | Compara precios, prepara piezas, arma el calendario de redes y revisa la web | Publicar una pieza o cambiar un precio |
| Recursos humanos | Prepara avisos y ordena postulaciones | Publicar un aviso o contactar a alguien |

## Reglas que comparten

1. **Leer es libre; escribir hacia afuera se aprueba.** Un borrador no necesita permiso, un envío sí.
2. **La base de datos se consulta con un usuario de solo lectura.**
3. **Los agentes no escriben contraseñas ni mueven dinero.**
4. **No decir «listo» sin comprobar el resultado** como lo vería la persona que lo va a usar.
5. **Cada corrección se convierte en regla.** Los errores se anotan con su causa y la regla nueva.

## Ejemplo de instrucciones de una tarea programada

Versión resumida y sin datos reales:

```text
Tarea: borrador de pedidos. Lunes a miércoles, 7:00.

1. Lee el stock exportado hoy. Si el archivo no es de hoy, detente y avisa.
2. Toma los proveedores que tocan según el calendario.
3. Calcula las cantidades con las reglas de reposición. No inventes cantidades.
4. Compara el total con el tope de caja. Si se pasa, recorta desde lo que menos vende
   y di qué quedó fuera.
5. Publica el borrador en el grupo interno.
6. No envíes nada al proveedor hasta tener un «sí» escrito para ese pedido.
7. Anota en la bitácora qué se hizo y qué falta.
```
