// Trazado Zipkin del front-end de Sock Shop sin reconstruir la imagen.
//
// Se precarga con `node -r /trazas/trazas.js server.js` (Node 4.8, el de la imagen
// weaveworksdemos/front-end:0.3.12) y se monta desde un ConfigMap. No cambia el código
// de la aplicación:
//
// - Cada petición entrante abre un dominio de Node (módulo `domain`) que lleva el
//   contexto de la traza. Node 4 no tiene async_hooks; los dominios sí se propagan por
//   temporizadores, nextTick, emisores creados dentro del dominio y, en este front-end,
//   por las retrollamadas de Redis de la sesión (node_redis 2.7 las enlaza al dominio
//   activo). La petición y la respuesta se añaden al dominio para que el cuerpo leído por
//   body-parser siga dentro de él. El dominio no tiene manejador de errores, así que una
//   excepción no capturada se comporta igual que sin trazado. Los bytes se cuentan
//   envolviendo emit, sin añadir oyentes de 'data' que cambiarían el modo del flujo.
// - La petición entrante produce un span SERVER: identificador de traza (el de las
//   cabeceras B3 si vienen, uno nuevo si no), identificador propio, padre (el span de las
//   cabeceras, si lo hay) y operación de entrada «MÉTODO /ruta» con los identificadores
//   de la ruta normalizados a {id}.
// - Cada llamada saliente con http.request dentro de un dominio trazado produce un span
//   CLIENT hijo del span de entrada y propaga el contexto con cabeceras B3
//   (X-B3-TraceId, X-B3-SpanId, X-B3-ParentSpanId, X-B3-Sampled: 1). Los servicios Java
//   (Sleuth) y Go (zipkin-go-opentracing) continúan la misma traza, de modo que el grafo
//   completo sale de una sola fuente. Lleva http.url, http.method, http.status_code y los
//   bytes de petición y de respuesta (http.request.size, http.response.size), las mismas
//   etiquetas que lee dependencias/aristas.py.
// - Etiquetas para el motor de diagnóstico (todas las del span, SERVER y CLIENT):
//   k8s.pod.name: la instancia (HOSTNAME del pod, el nombre que le da Kubernetes);
//   http.response.size: bytes del cuerpo de la respuesta contados, no tomados de la cabecera
//     (en el SERVER, los que la aplicación escribe con write/end; en el CLIENT, los que llegan);
//   http.response.hash: SHA-256 del cuerpo de la respuesta, calculado de forma incremental
//     sobre los mismos trozos que se cuentan;
//   http.response.hash.canonico: SHA-256 de la forma canónica del cuerpo cuando es JSON
//     (Content-Type con «json»): claves ordenadas y listas de valores simples ordenadas, la
//     misma forma que refactor/s5/cache.js. catalogue devuelve las etiquetas de cada producto
//     en orden variable, así que la huella tal cual cambia sin que cambie el contenido. Solo
//     se calcula si el cuerpo cabe en CANONICO_MAX bytes; si no, la etiqueta no aparece;
//   http.response.content_encoding: la cabecera Content-Encoding de la respuesta, o
//     «identity» si no la hay; con ella «sin comprimir» es comprobable, no solo declarado;
//   http.response.content_length: la cabecera Content-Length si existe y difiere de lo contado;
//   trazado.resolucion_us: resolución de los instantes, 1 µs (reloj de process.hrtime
//     anclado a Date.now() al cargar el módulo).
// - Los spans se envían por lotes, una vez por segundo, en JSON Zipkin v2 al colector
//   del Jaeger existente (zipkin.jaeger:9411/api/v2/spans). Si el colector no responde,
//   el lote se descarta y se cuenta; la aplicación no espera nunca al colector.
//
// Variables: TRAZAS_ZIPKIN (URL del colector), TRAZAS_SERVICIO (nombre del servicio).
'use strict';

var http = require('http');
var domain = require('domain');
var crypto = require('crypto');
var url = require('url');

var DESTINO = process.env.TRAZAS_ZIPKIN || 'http://zipkin.jaeger.svc.cluster.local:9411/api/v2/spans';
var SERVICIO = process.env.TRAZAS_SERVICIO || 'front-end';
var PERIODO_MS = 1000;
var COLA_MAX = 20000;
var INSTANCIA = process.env.HOSTNAME || null;
var RESOLUCION_US = '1';
var CANONICO_MAX = 4 * 1024 * 1024;

var requestOriginal = http.request;
var emitOriginal = http.Server.prototype.emit;
var cola = [];
var estadisticas = {enviados: 0, descartados: 0, lotes_fallidos: 0};

var BASE_US = Date.now() * 1000;
var BASE_HR = hrUs();

function extender(destino, origen) {
  Object.keys(origen || {}).forEach(function (k) { destino[k] = origen[k]; });
  return destino;
}

function hrUs() {
  var t = process.hrtime();
  return t[0] * 1e6 + Math.floor(t[1] / 1e3);
}

function ahoraUs() {
  return BASE_US + (hrUs() - BASE_HR);
}

function id64() {
  return crypto.randomBytes(8).toString('hex');
}

// Forma canónica de un JSON (idéntica a refactor/s5/cache.js): claves ordenadas y listas de
// valores simples ordenadas; las listas de objetos conservan su orden.
function canonico(v) {
  if (Array.isArray(v)) {
    var hijos = v.map(canonico);
    var simples = hijos.every(function (h) { return h === null || typeof h !== 'object'; });
    return simples ? hijos.slice().sort(function (a, b) {
      var x = JSON.stringify(a), y = JSON.stringify(b);
      return x < y ? -1 : x > y ? 1 : 0;
    }) : hijos;
  }
  if (v && typeof v === 'object') {
    var out = {};
    Object.keys(v).sort().forEach(function (k) { out[k] = canonico(v[k]); });
    return out;
  }
  return v;
}

function bytesDe(trozo, codificacion) {
  if (Buffer.isBuffer(trozo)) {
    return trozo;
  }
  var cod = typeof codificacion === 'string' ? codificacion : 'utf8';
  return Buffer.from && Buffer.from !== Uint8Array.from ? Buffer.from(String(trozo), cod) : new Buffer(String(trozo), cod);
}

// Huella de un cuerpo que llega por trozos: tamaño, SHA-256 incremental y, si es JSON y cabe,
// la huella de su forma canónica.
function Huella() {
  this.bytes = 0;
  this.hash = crypto.createHash('sha256');
  this.trozos = null;
  this.guardados = 0;
}

Huella.prototype.json = function () {
  if (this.trozos === null) {
    this.trozos = [];
  }
};

Huella.prototype.agregar = function (trozo, codificacion) {
  var b = bytesDe(trozo, codificacion);
  this.bytes += b.length;
  this.hash.update(b);
  if (this.trozos !== null) {
    if (this.guardados + b.length <= CANONICO_MAX) {
      this.trozos.push(b);
      this.guardados += b.length;
    } else {
      this.trozos = false;
    }
  }
};

Huella.prototype.etiquetas = function (etiquetas, cabeceras) {
  etiquetas['http.response.size'] = String(this.bytes);
  etiquetas['http.response.hash'] = this.hash.digest('hex');
  if (this.trozos) {
    try {
      var texto = Buffer.concat(this.trozos).toString('utf8');
      etiquetas['http.response.hash.canonico'] = crypto.createHash('sha256')
        .update(JSON.stringify(canonico(JSON.parse(texto))), 'utf8').digest('hex');
    } catch (e) {
      etiquetas['http.response.hash.canonico.error'] = 'el cuerpo no es JSON válido';
    }
  }
  var codificacion = cabeceras['content-encoding'];
  etiquetas['http.response.content_encoding'] = codificacion ? String(codificacion) : 'identity';
  var largo = cabeceras['content-length'];
  if (largo !== undefined && largo !== null && String(largo) !== String(this.bytes)) {
    etiquetas['http.response.content_length'] = String(largo);
  }
  return etiquetas;
};

// Cabecera de una respuesta servida: la fijada con setHeader o, si se pasó a writeHead, la del
// texto de cabeceras ya compuesto (res._header).
function cabeceraRes(res, nombre) {
  var v = res.getHeader ? res.getHeader(nombre) : undefined;
  if (v !== undefined && v !== null) {
    return v;
  }
  var crudo = typeof res._header === 'string' ? res._header : '';
  var m = new RegExp('\\r\\n' + nombre + ':[ \\t]*([^\\r\\n]*)', 'i').exec(crudo);
  return m ? m[1] : undefined;
}

function esJson(tipo) {
  return typeof tipo === 'string' && tipo.toLowerCase().indexOf('json') >= 0;
}

var SEGMENTO_ID = /^([0-9a-f]{24}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9]+)$/i;

function normalizar(ruta) {
  var limpia = (ruta || '/').split('?')[0];
  return limpia.split('/').map(function (s) { return SEGMENTO_ID.test(s) ? '{id}' : s; }).join('/') || '/';
}

function cabecera(req, nombre) {
  var v = req.headers[nombre.toLowerCase()];
  return typeof v === 'string' && v.length ? v : null;
}

function contextoEntrante(req) {
  var traza = cabecera(req, 'X-B3-TraceId');
  return {
    traceId: traza || id64(),
    spanId: id64(),
    parentId: traza ? cabecera(req, 'X-B3-SpanId') : null
  };
}

// Cuenta los bytes de un flujo sin añadirle oyentes: un oyente de 'data' lo pondría en
// modo flujo antes de que la aplicación se suscriba y se perderían datos.
function contarDatos(flujo, alDato, alFinal) {
  var emitir = flujo.emit;
  flujo.emit = function (evento, trozo) {
    if (evento === 'data' && trozo) {
      alDato(trozo);
    } else if (evento === 'end' && alFinal) {
      alFinal();
    }
    return emitir.apply(flujo, arguments);
  };
}

function encolar(span) {
  if (cola.length >= COLA_MAX) {
    estadisticas.descartados += 1;
    return;
  }
  cola.push(span);
}

function span(ctx, id, padre, nombre, tipo, inicio, fin, remoto, etiquetas) {
  var s = {
    traceId: ctx.traceId,
    id: id,
    name: nombre,
    kind: tipo,
    timestamp: inicio,
    duration: Math.max(1, fin - inicio),
    localEndpoint: {serviceName: SERVICIO},
    tags: etiquetas
  };
  if (INSTANCIA) {
    etiquetas['k8s.pod.name'] = INSTANCIA;
  }
  etiquetas['trazado.resolucion_us'] = RESOLUCION_US;
  if (padre) {
    s.parentId = padre;
  }
  if (remoto) {
    s.remoteEndpoint = {serviceName: remoto};
  }
  return s;
}

// Entrada --------------------------------------------------------------------------

http.Server.prototype.emit = function (tipo, req, res) {
  if (tipo !== 'request') {
    return emitOriginal.apply(this, arguments);
  }
  var servidor = this;
  var args = arguments;
  var ctx = contextoEntrante(req);
  var inicio = ahoraUs();
  var bytesEntrada = 0;
  var cerrado = false;
  var d = domain.create();
  d.__traza = ctx;
  d.add(req);
  d.add(res);
  contarDatos(req, function (trozo) { bytesEntrada += bytesDe(trozo).length; }, null);
  var salida = new Huella();
  var tipoVisto = false;
  function verTipo() {
    if (!tipoVisto) {
      tipoVisto = true;
      if (esJson(cabeceraRes(res, 'content-type'))) {
        salida.json();
      }
    }
  }
  var escribirRes = res.write;
  var acabarRes = res.end;
  // Lo que la aplicación escribe, después de cualquier middleware que envuelva write (p. ej. una
  // compresión): son los bytes que salen por el socket, sin cabeceras ni troceado. En Node 4,
  // end(datos) llama a this.write(datos); la marca evita contarlos dos veces.
  var enEnd = false;
  res.write = function (trozo, codificacion) {
    if (!enEnd && trozo && typeof trozo !== 'function') {
      verTipo();
      salida.agregar(trozo, codificacion);
    }
    return escribirRes.apply(res, arguments);
  };
  res.end = function (trozo, codificacion) {
    if (!enEnd && trozo && typeof trozo !== 'function') {
      verTipo();
      salida.agregar(trozo, codificacion);
    }
    var previo = enEnd;
    enEnd = true;
    try {
      return acabarRes.apply(res, arguments);
    } finally {
      enEnd = previo;
    }
  };
  function terminar(abortada) {
    if (cerrado) {
      return;
    }
    cerrado = true;
    var etiquetas = {
      'http.method': req.method,
      'http.path': (req.url || '').split('?')[0],
      'http.status_code': String(res.statusCode),
      'http.request.size': String(bytesEntrada)
    };
    var cabeceras = {'content-encoding': cabeceraRes(res, 'content-encoding'),
                     'content-length': cabeceraRes(res, 'content-length')};
    salida.etiquetas(etiquetas, cabeceras);
    if (abortada) {
      etiquetas.error = 'conexión cerrada antes de responder';
    }
    encolar(span(ctx, ctx.spanId, ctx.parentId, req.method + ' ' + normalizar(req.url), 'SERVER', inicio, ahoraUs(), null, etiquetas));
  }
  res.on('finish', function () { terminar(false); });
  res.on('close', function () { terminar(true); });
  return d.run(function () {
    return emitOriginal.apply(servidor, args);
  });
};

// Salida ---------------------------------------------------------------------------

function opcionesDe(opciones) {
  if (typeof opciones === 'string') {
    return url.parse(opciones);
  }
  return extender({}, opciones);
}

function urlDe(o) {
  var host = o.hostname || o.host || 'localhost';
  if (host.indexOf(':') >= 0 && !o.hostname) {
    host = host.split(':')[0];
  }
  var puerto = o.port ? ':' + o.port : '';
  return (o.protocol || 'http:') + '//' + host + puerto + (o.path || '/');
}

http.request = function (opciones, retro) {
  var d = process.domain;
  var ctx = d && d.__traza;
  if (!ctx) {
    return requestOriginal.apply(http, arguments);
  }
  var o = opcionesDe(opciones);
  var cabeceras = extender({}, o.headers);
  var id = id64();
  cabeceras['X-B3-TraceId'] = ctx.traceId;
  cabeceras['X-B3-SpanId'] = id;
  cabeceras['X-B3-ParentSpanId'] = ctx.spanId;
  cabeceras['X-B3-Sampled'] = '1';
  o.headers = cabeceras;
  var destino = urlDe(o);
  var remoto = (o.hostname || o.host || '').split(':')[0].split('.')[0] || null;
  var metodo = (o.method || 'GET').toUpperCase();
  var inicio = ahoraUs();
  var bytesSalida = 0;
  var entrada = new Huella();
  var cabecerasRespuesta = {};
  var estado = null;
  var hecho = false;
  var req = requestOriginal.call(http, o, retro);
  var escribir = req.write;
  var acabar = req.end;
  req.write = function (trozo) {
    if (trozo && typeof trozo !== 'function') {
      bytesSalida += Buffer.byteLength(trozo);
    }
    return escribir.apply(req, arguments);
  };
  req.end = function (trozo) {
    if (trozo && typeof trozo !== 'function') {
      bytesSalida += Buffer.byteLength(trozo);
    }
    return acabar.apply(req, arguments);
  };
  function cerrar(error) {
    if (hecho) {
      return;
    }
    hecho = true;
    var etiquetas = {
      'http.method': metodo,
      'http.url': destino,
      'http.request.size': String(bytesSalida),
      'peer.service': remoto || ''
    };
    if (estado !== null) {
      etiquetas['http.status_code'] = String(estado);
      entrada.etiquetas(etiquetas, cabecerasRespuesta);
    }
    if (error) {
      etiquetas.error = String(error.message || error).slice(0, 200);
    }
    encolar(span(ctx, id, ctx.spanId, metodo + ' ' + normalizar(o.path), 'CLIENT', inicio, ahoraUs(), remoto, etiquetas));
  }
  req.on('response', function (res) {
    estado = res.statusCode;
    cabecerasRespuesta = res.headers || {};
    if (esJson(cabecerasRespuesta['content-type'])) {
      entrada.json();
    }
    contarDatos(res, function (trozo) { entrada.agregar(trozo); }, function () { cerrar(null); });
    res.on('aborted', function () { cerrar(new Error('respuesta abortada')); });
  });
  req.on('error', function (err) { cerrar(err); });
  return req;
};

http.get = function (opciones, retro) {
  var req = http.request(opciones, retro);
  req.end();
  return req;
};

// Exportación ----------------------------------------------------------------------

function enviar() {
  if (!cola.length) {
    return;
  }
  var lote = cola;
  cola = [];
  var cuerpo = JSON.stringify(lote);
  var o = url.parse(DESTINO);
  o.method = 'POST';
  o.headers = {'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(cuerpo)};
  var req = requestOriginal.call(http, o, function (res) {
    res.resume();
    if (res.statusCode >= 300) {
      estadisticas.lotes_fallidos += 1;
      estadisticas.descartados += lote.length;
    } else {
      estadisticas.enviados += lote.length;
    }
  });
  req.on('error', function () {
    estadisticas.lotes_fallidos += 1;
    estadisticas.descartados += lote.length;
  });
  req.setTimeout(5000, function () { req.abort(); });
  req.end(cuerpo);
}

var temporizador = setInterval(enviar, PERIODO_MS);
if (temporizador.unref) {
  temporizador.unref();
}

module.exports = {
  normalizar: normalizar,
  canonico: canonico,
  estadisticas: estadisticas,
  enviar: enviar,
  pendientes: function () { return cola.length; }
};
