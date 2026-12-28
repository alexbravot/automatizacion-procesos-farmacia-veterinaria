// Las mismas reglas que los módulos de automatizacion/, para usarlas desde el navegador.
// El dinero va en céntimos enteros.
const SEMANAS = 12, DIAS_HISTORIAL = SEMANAS * 7;
const suma = (xs) => xs.reduce((a, b) => a + b, 0);
const techo = (a, b) => Math.ceil(a / b);
const comparar = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

function numero(texto, campo, linea) {
  const t = String(texto ?? "").trim().replace(",", ".");
  const n = Number(t);
  if (t === "" || !Number.isFinite(n)) throw new Error(`Fila ${linea}: «${campo}» debe ser un número y dice «${texto ?? ""}».`);
  return n;
}

function leerCSV(texto, columnas) {
  const lineas = texto.replace(/^\uFEFF/, "").split(/\r?\n/).filter((l) => l.trim());
  if (lineas.length < 2) throw new Error("El archivo no tiene filas con datos.");
  const sep = lineas[0].includes(";") ? ";" : ",";
  const cabecera = lineas[0].split(sep).map((c) => c.trim().toLowerCase());
  const faltan = columnas.filter((c) => !cabecera.includes(c));
  if (faltan.length) throw new Error("Faltan estas columnas: " + faltan.join(", ") + ".");
  return lineas.slice(1).map((l, i) => {
    const partes = l.split(sep);
    if (partes.length !== cabecera.length) {
      throw new Error(`Fila ${i + 2}: tiene ${partes.length} columnas y deberían ser ${cabecera.length}. Revisa que ningún texto lleve «${sep}».`);
    }
    return { ...Object.fromEntries(cabecera.map((c, j) => [c, partes[j].trim()])), _linea: i + 2 };
  });
}

function leerProductos(texto) {
  const semanas = Array.from({ length: SEMANAS }, (_, i) => `s${i + 1}`);
  const filas = leerCSV(texto, ["codigo", "producto", "proveedor", "stock", "costo", "precio", "unid_caja", ...semanas]);
  const vistos = new Set();
  return filas.map((f) => {
    if (vistos.has(f.codigo)) throw new Error(`Fila ${f._linea}: el código «${f.codigo}» está repetido.`);
    vistos.add(f.codigo);
    return {
      codigo: f.codigo, producto: f.producto, proveedor: f.proveedor,
      stock: Math.trunc(numero(f.stock, "stock", f._linea)),
      costo: Math.round(numero(f.costo, "costo", f._linea) * 100),
      precio: Math.round(numero(f.precio, "precio", f._linea) * 100),
      caja: Math.max(1, Math.trunc(numero(f.unid_caja, "unid_caja", f._linea))),
      ventas: semanas.map((s) => numero(f[s], s, f._linea)),
    };
  });
}

function clasificarABC(productos) {
  const valor = new Map(productos.map((p) => [p.codigo, suma(p.ventas) * p.precio]));
  const total = suma([...valor.values()]);
  const clases = {};
  let acumulado = 0;
  for (const [codigo, v] of [...valor].sort((a, b) => b[1] - a[1] || comparar(a[0], b[0]))) {
    clases[codigo] = v > 0 && acumulado * 100 < 80 * total ? "A" : v > 0 && acumulado * 100 < 95 * total ? "B" : "C";
    acumulado += v;
  }
  return clases;
}

function diasDeStock(p) {
  const total = suma(p.ventas);
  return total ? (Math.max(p.stock, 0) * DIAS_HISTORIAL) / total : null;
}

function cantidadAPedir(p, dias) {
  const semanas = p.ventas.filter((v) => v > 0).length;
  const stock = Math.max(p.stock, 0);
  if (semanas >= 4) {
    const objetivo = techo(suma(p.ventas) * dias, DIAS_HISTORIAL);
    if (stock >= objetivo) return [0, "Alcanza el stock"];
    return [techo(objetivo - stock, p.caja) * p.caja, `Vendió en ${semanas} de 12 semanas`];
  }
  if (semanas >= 2) {
    if (stock > 0) return [0, "Rota poco y todavía queda"];
    return [p.caja, `Rota poco (${semanas} de 12 semanas) y está en 0`];
  }
  return [0, "Casi no se vende"];
}

function armarPedido(productos, tope, dias) {
  const clases = clasificarABC(productos);
  const candidatos = [], sinPedir = [];
  for (const p of productos) {
    let [cantidad, motivo] = cantidadAPedir(p, dias);
    if (p.stock < 0) motivo += " · stock negativo: contar";
    const fila = { ...p, clase: clases[p.codigo], cantidad, motivo, importe: cantidad * p.costo, dias: diasDeStock(p) };
    (cantidad ? candidatos : sinPedir).push(fila);
  }
  candidatos.sort((a, b) => comparar(a.clase, b.clase) || a.dias - b.dias || comparar(a.codigo, b.codigo));
  const pedido = [], postergado = [];
  let total = 0;
  for (const f of candidatos) {
    if (total + f.importe <= tope) { pedido.push(f); total += f.importe; } else postergado.push(f);
  }
  return { pedido, postergado, sinPedir, total };
}

function mensajeProveedor(proveedor, filas) {
  const lineas = filas.map((f) => f.caja > 1
    ? `• ${f.producto}: ${f.cantidad / f.caja} caja(s) x ${f.caja}`
    : `• ${f.producto}: ${f.cantidad} unid.`);
  return [`Hola, este es el pedido para ${proveedor}:`, "", ...lineas, "", "¿Me confirmas stock y fecha de entrega? Gracias."].join("\n");
}

function leerMovimientos(texto) {
  return leerCSV(texto, ["id", "hora", "monto"]).map((f) => {
    const h = /^(\d{1,2}):(\d{2})$/.exec(f.hora);
    if (!h) throw new Error(`Fila ${f._linea}: la hora debe ser como 14:35 y dice «${f.hora}».`);
    return { id: f.id, hora: f.hora, min: +h[1] * 60 + +h[2], monto: Math.round(numero(f.monto, "monto", f._linea) * 100) };
  });
}

function emparejar(ventas, pagos, condicion) {
  const pares = [];
  ventas.forEach((v, i) => pagos.forEach((p, j) => { if (condicion(v, p)) pares.push([Math.abs(v.min - p.min), i, j]); }));
  pares.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]);
  const usadas = new Set(), usados = new Set(), unidos = [];
  for (const [, i, j] of pares) {
    if (usadas.has(i) || usados.has(j)) continue;
    usadas.add(i); usados.add(j); unidos.push([ventas[i], pagos[j]]);
  }
  return [unidos, ventas.filter((_, i) => !usadas.has(i)), pagos.filter((_, j) => !usados.has(j))];
}

function cruzarCaja(ventas, pagos, ventana = 60, ventanaError = 10) {
  const cerca = (v, p, m) => Math.abs(v.min - p.min) <= m;
  const [ok, v1, p1] = emparejar(ventas, pagos, (v, p) => v.monto === p.monto && cerca(v, p, ventana));
  const [montoDistinto, ventaSinPago, pagoSinVenta] = emparejar(v1, p1, (v, p) => cerca(v, p, ventanaError));
  return { ok, montoDistinto, ventaSinPago, pagoSinVenta };
}

function porAgotarse(productos, diasAviso) {
  const clases = clasificarABC(productos);
  return productos
    .map((p) => ({ ...p, clase: clases[p.codigo], dias: diasDeStock(p), semanas: p.ventas.filter((v) => v > 0).length }))
    .filter((p) => p.semanas >= 4 && p.clase !== "C" && p.dias <= diasAviso)
    .sort((a, b) => comparar(a.clase, b.clase) || a.dias - b.dias || comparar(a.codigo, b.codigo));
}

const margen = (precio, costo) => (precio - costo) / precio;

function analizarPrecio(p, competencia, piso) {
  const actual = margen(p.precio, p.costo), min = Math.min(...competencia), max = Math.max(...competencia);
  let propuesto = p.precio, accion;
  if (p.precio > max) accion = "Revisar: somos los más caros";
  else if (actual >= piso) accion = "Mantener";
  else if (p.precio < min) {
    // Se sube lo justo: hasta el piso de margen, sin pasar al competidor más barato.
    propuesto = Math.min(techo(p.costo * 100, Math.round((1 - piso) * 100)), min);
    accion = "Subir";
  } else accion = "Negociar el costo con el proveedor";
  return { producto: p.producto, precio: p.precio, propuesto, margen: actual, margenNuevo: margen(propuesto, p.costo), min, max, accion };
}

function compararPrecios(productos, texto, piso) {
  const porCodigo = new Map();
  for (const f of leerCSV(texto, ["codigo", "tienda", "precio"])) {
    if (!porCodigo.has(f.codigo)) porCodigo.set(f.codigo, []);
    porCodigo.get(f.codigo).push(Math.round(numero(f.precio, "precio", f._linea) * 100));
  }
  return productos.filter((p) => porCodigo.has(p.codigo)).map((p) => {
    if (p.precio <= 0) throw new Error(`«${p.producto}» no tiene precio de venta.`);
    return analizarPrecio(p, porCodigo.get(p.codigo), piso);
  });
}

// Las fechas van como texto AAAA-MM-DD: así se comparan bien y no dependen de la zona horaria.
const HORAS = ["10:00", "13:00", "16:00", "19:00"];
const DIAS = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"];
const sumarDias = (iso, n) => new Date(Date.parse(iso + "T00:00:00Z") + n * 86400000).toISOString().slice(0, 10);
const fechaCorta = (iso) => `${DIAS[new Date(iso + "T00:00:00Z").getUTCDay()]} ${iso.slice(8)}/${iso.slice(5, 7)}`;

function fechaValida(texto, campo, linea) {
  const ok = /^\d{4}-\d{2}-\d{2}$/.test(texto) && !Number.isNaN(Date.parse(texto + "T00:00:00Z")) && sumarDias(texto, 0) === texto;
  if (!ok) throw new Error(`Fila ${linea}: «${campo}» debe ser una fecha como 2027-01-04 y dice «${texto}».`);
  return texto;
}

function leerPiezas(texto) {
  return leerCSV(texto, ["id", "pieza", "codigo", "precio", "desde", "hasta", "veces"]).map((f) => ({
    id: f.id, pieza: f.pieza, codigo: f.codigo,
    precio: f.precio ? Math.round(numero(f.precio, "precio", f._linea) * 100) : null,
    desde: fechaValida(f.desde, "desde", f._linea), hasta: fechaValida(f.hasta, "hasta", f._linea),
    veces: Math.trunc(numero(f.veces, "veces", f._linea)),
  }));
}

function motivoParaNoPublicar(pieza, productos, inicio, fin) {
  if (pieza.hasta < inicio) return "Vencida: retirar";
  if (pieza.desde > fin) return "Todavía no empieza";
  if (!pieza.codigo) return null;
  const producto = productos.get(pieza.codigo);
  if (!producto) return "El producto no está en la lista";
  if (producto.stock <= 0) return "Producto agotado";
  if (pieza.precio !== null && pieza.precio !== producto.precio) return "El precio no coincide con el de caja";
  return null;
}

function planificarRedes(piezas, productos, inicio, maximo) {
  const porCodigo = new Map(productos.map((p) => [p.codigo, p]));
  const fechas = Array.from({ length: 7 }, (_, i) => sumarDias(inicio, i));
  const dias = new Map(fechas.map((f) => [f, []]));
  const fuera = [], incompletas = [];
  for (const p of [...piezas].sort((a, b) => comparar(a.hasta, b.hasta) || comparar(a.id, b.id))) {
    const motivo = motivoParaNoPublicar(p, porCodigo, fechas[0], fechas[6]);
    if (motivo) { fuera.push([p, motivo]); continue; }
    const elegidos = fechas
      .filter((f) => p.desde <= f && f <= p.hasta && dias.get(f).length < maximo)
      .sort((a, b) => dias.get(a).length - dias.get(b).length || comparar(a, b))
      .slice(0, Math.max(0, p.veces));
    elegidos.forEach((f) => dias.get(f).push(p));
    if (elegidos.length < p.veces) incompletas.push([p, elegidos.length]);
  }
  return { calendario: fechas.flatMap((f) => dias.get(f).map((p, i) => [f, HORAS[i], p])), fuera, incompletas };
}
