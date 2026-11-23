// Caché en memoria de las lecturas del front-end de Sock Shop a catalogue (R5, campaña S5).
//
// Se precarga con `node -r /cache/cache.js server.js` (Node 4.8, imagen
// weaveworksdemos/front-end:0.3.12) y se monta desde un ConfigMap, sin cambiar la imagen ni el
// código de la aplicación. Puede convivir con el trazado (`node -r /trazas/trazas.js -r
// /cache/cache.js server.js`): la caché envuelve la biblioteca `request` y el trazado envuelve
// `http.request`, de modo que un acierto no produce span cliente y un fallo sí.
//
// Qué hace:
//
// - Sustituye el módulo `request` que carga la aplicación por un envoltorio con la misma interfaz.
//   Una llamada es candidata si va a catalogue (anfitrión `catalogue` o `catalogue.<dominio>`),
//   con método GET, con retrollamada y fuera de /catalogue/images (las imágenes se reenvían como
//   flujo y nunca se cachean). Todo lo demás pasa sin tocar a la biblioteca original.
// - Con la caché encendida, una candidata se busca por su clave de lectura: método y URL completa
//   con los parámetros de la consulta ordenados por nombre (la clave κ de la especificación,
//   01 §1.1). Si hay una entrada vigente se responde desde memoria, en el siguiente tick y dentro
//   del dominio activo, con el mismo código, cabeceras y cuerpo; si no, se llama a catalogue y,
//   si responde 200 sin error, se guarda la respuesta con caducidad fija desde el llenado
//   (instante de respuesta + tau_s; un acierto no renueva la entrada), igual que la simulación de
//   01 §1.4.4. No se agrupan fallos concurrentes de la misma clave.
// - Apagada (estado inicial), las candidatas van a catalogue por la biblioteca original y solo se
//   cuentan: el comportamiento observable es el original.
// - Punto de control en un puerto propio (CACHE_PUERTO, 8090), con la misma interfaz que las
//   imágenes con bandera: POST /admin/brazo {"cache": bool, "tau_s": n, "registro": bool} fija el
//   estado (una clave desconocida o un valor no admitido devuelve 400 sin cambiar nada; cualquier
//   cambio de cache o tau_s vacía la caché) y GET /admin/estado devuelve el estado y los
//   contadores acumulados desde el arranque: lecturas candidatas, aciertos, llamadas a catalogue,
//   escrituras vistas hacia catalogue (la W de la especificación), errores, entradas y bytes
//   guardados. Con "registro" encendido se guardan las últimas CACHE_REGISTRO lecturas candidatas
//   (instantes, clave, huella sha256 del cuerpo tal cual y de su forma canónica, y si fue
//   acierto), que se leen con
//   GET /admin/lecturas y se vacían con POST /admin/lecturas/vaciar: es la distribución real de
//   claves con la que se simula la tasa de acierto.
//
// Variables: CACHE_PUERTO (8090), CACHE_TAU_S (60), CACHE_REGISTRO (20000), CACHE_ENCENDIDA
// ("1" para arrancar encendida; por omisión apagada), CACHE_ANFITRIONES (catalogue; lista
// separada por comas, para la prueba sin clúster).
'use strict';

var Module = require('module');
var http = require('http');
var url = require('url');
var crypto = require('crypto');
var os = require('os');
var EventEmitter = require('events').EventEmitter;

var PUERTO = parseInt(process.env.CACHE_PUERTO || '8090', 10);
var REGISTRO_MAX = parseInt(process.env.CACHE_REGISTRO || '20000', 10);
var TAU_MAX_S = 3600;
var ANFITRIONES = (process.env.CACHE_ANFITRIONES || 'catalogue').split(',');

var estado = {
  cache: process.env.CACHE_ENCENDIDA === '1',
  tau_s: parseFloat(process.env.CACHE_TAU_S || '60'),
  registro: false
};
var contadores = {lecturas: 0, aciertos: 0, al_proveedor: 0, guardadas: 0, caducadas: 0, no_guardables: 0,
                  escrituras_vistas: 0, sin_retrollamada: 0, errores: 0, vaciados: 0};
var entradas = {};          // clave -> {expira_ms, estado, cabeceras, cuerpo, bytes, huella}
var n_entradas = 0;
var bytes_guardados = 0;
var registro = [];

function ahoraUs() {
  return Date.now() * 1000;
}

function huella(cuerpo) {
  return crypto.createHash('sha256').update(cuerpo == null ? '' : String(cuerpo)).digest('hex');
}

// Forma canónica de un JSON: claves ordenadas y listas de valores simples ordenadas. catalogue
// devuelve las etiquetas de cada producto en orden variable, así que la huella del cuerpo tal cual
// cambia entre lecturas sin que cambie el contenido; la canónica no.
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

function huellaCanonica(cuerpo) {
  try {
    return huella(JSON.stringify(canonico(JSON.parse(cuerpo))));
  } catch (e) {
    return huella(cuerpo);
  }
}

function esCatalogue(destino) {
  var u = typeof destino === 'string' ? url.parse(destino) : null;
  if (!u || !u.hostname) {
    return null;
  }
  for (var i = 0; i < ANFITRIONES.length; i++) {
    if (u.hostname === ANFITRIONES[i] || u.hostname.indexOf(ANFITRIONES[i] + '.') === 0) {
      return u;
    }
  }
  return null;
}

// Clave de lectura: método, esquema, anfitrión, ruta sin normalizar y consulta ordenada por nombre.
function clave(metodo, u) {
  var consulta = (u.query || '').split('&').filter(function (p) { return p.length; });
  consulta.sort(function (a, b) {
    var na = a.split('=')[0], nb = b.split('=')[0];
    return na < nb ? -1 : na > nb ? 1 : (a < b ? -1 : a > b ? 1 : 0);
  });
  return metodo + ' ' + u.protocol + '//' + u.host + (u.pathname || '/') + (consulta.length ? '?' + consulta.join('&') : '');
}

function vaciar() {
  entradas = {};
  n_entradas = 0;
  bytes_guardados = 0;
  contadores.vaciados += 1;
}

function anotar(fila) {
  if (!estado.registro) {
    return;
  }
  registro.push(fila);
  if (registro.length > REGISTRO_MAX) {
    registro.splice(0, registro.length - REGISTRO_MAX);
  }
}

function initParams(uri, options, callback) {
  if (typeof options === 'function') {
    callback = options;
  }
  var params = {};
  var k;
  if (typeof options === 'object' && options !== null) {
    for (k in options) { params[k] = options[k]; }
    params.uri = uri;
  } else if (typeof uri === 'string') {
    params.uri = uri;
  } else {
    for (k in uri) { params[k] = uri[k]; }
  }
  params.callback = callback || params.callback;
  return params;
}

function respuestaFalsa(entrada, destino) {
  return {statusCode: entrada.estado, headers: entrada.cabeceras, body: entrada.cuerpo, desdeCache: true,
          request: {uri: url.parse(destino), method: 'GET'}};
}

// Decide sobre una llamada ya normalizada. Devuelve el valor de retorno o undefined para dejarla pasar.
function atender(original, params, metodo) {
  var destino = params.uri || params.url;
  if (destino && typeof destino === 'object' && destino.href) {
    destino = destino.href;
  }
  var u = esCatalogue(destino);
  if (!u) {
    return undefined;
  }
  metodo = (metodo || params.method || 'GET').toUpperCase();
  if (metodo !== 'GET' && metodo !== 'HEAD') {
    contadores.escrituras_vistas += 1;
    return undefined;
  }
  if (metodo !== 'GET' || (u.pathname || '').indexOf('/catalogue/images') === 0) {
    return undefined;
  }
  if (typeof params.callback !== 'function') {
    contadores.sin_retrollamada += 1;
    return undefined;
  }
  contadores.lecturas += 1;
  var k = clave(metodo, u);
  var t0 = ahoraUs();
  var retro = params.callback;
  if (estado.cache) {
    var e = entradas[k];
    if (e && Date.now() < e.expira_ms) {
      contadores.aciertos += 1;
      anotar({t0_us: t0, t1_us: t0, clave: k, huella: e.huella, huella_canonica: null, acierto: true, bytes: e.bytes,
              estado: e.estado});
      var falso = new EventEmitter();
      process.nextTick(function () {
        retro.call(falso, null, respuestaFalsa(e, destino), e.cuerpo);
      });
      return falso;
    }
    if (e) {
      contadores.caducadas += 1;
      delete entradas[k];
      n_entradas -= 1;
      bytes_guardados -= e.bytes;
    }
  }
  contadores.al_proveedor += 1;
  var encendidaAlLlamar = estado.cache;
  var generacion = contadores.vaciados;
  params.callback = function (error, response, body) {
    var t1 = ahoraUs();
    if (error) {
      contadores.errores += 1;
    }
    var h = estado.registro || encendidaAlLlamar ? huella(body) : null;
    anotar({t0_us: t0, t1_us: t1, clave: k, huella: h, huella_canonica: estado.registro ? huellaCanonica(body) : null,
            acierto: false, bytes: body == null ? 0 : String(body).length, estado: response ? response.statusCode : null});
    // Solo se guarda si la caché sigue encendida y no se vació mientras la llamada estaba en curso.
    if (encendidaAlLlamar && estado.cache && generacion === contadores.vaciados) {
      if (!error && response && response.statusCode === 200 && typeof body === 'string') {
        var previa = entradas[k];
        if (previa) {
          n_entradas -= 1;
          bytes_guardados -= previa.bytes;
        }
        var cabeceras = {};
        Object.keys(response.headers || {}).forEach(function (c) { cabeceras[c] = response.headers[c]; });
        entradas[k] = {expira_ms: Date.now() + estado.tau_s * 1000, estado: 200, cabeceras: cabeceras, cuerpo: body,
                       bytes: Buffer.byteLength(body), huella: h};
        n_entradas += 1;
        bytes_guardados += entradas[k].bytes;
        contadores.guardadas += 1;
      } else {
        contadores.no_guardables += 1;
      }
    }
    return retro.apply(this, arguments);
  };
  return original(params, params.callback);
}

function envolver(original) {
  function envuelto(uri, options, callback) {
    if (typeof uri === 'undefined') {
      return original(uri, options, callback);
    }
    var params = initParams(uri, options, callback);
    var r = atender(original, params, params.method);
    return r === undefined ? original(params, params.callback) : r;
  }
  Object.keys(original).forEach(function (k) { envuelto[k] = original[k]; });
  envuelto.get = function (uri, options, callback) {
    var params = initParams(uri, options, callback);
    params.method = 'GET';
    var r = atender(original, params, 'GET');
    return r === undefined ? original(params, params.callback) : r;
  };
  return envuelto;
}

var cargarOriginal = Module._load;
var envueltos = [];
Module._load = function (peticion, padre, esPrincipal) {
  var exportado = cargarOriginal.apply(this, arguments);
  if (peticion !== 'request' || typeof exportado !== 'function') {
    return exportado;
  }
  for (var i = 0; i < envueltos.length; i++) {
    if (envueltos[i][0] === exportado) {
      return envueltos[i][1];
    }
  }
  var envuelto = envolver(exportado);
  envueltos.push([exportado, envuelto]);
  return envuelto;
};

// Punto de control -----------------------------------------------------------------------------

function vista() {
  return {
    cache: estado.cache,
    tau_s: estado.tau_s,
    registro: estado.registro,
    instancia: os.hostname(),
    entradas: n_entradas,
    bytes_guardados: bytes_guardados,
    registradas: registro.length,
    lecturas: contadores.lecturas,
    aciertos: contadores.aciertos,
    al_proveedor: contadores.al_proveedor,
    guardadas: contadores.guardadas,
    caducadas: contadores.caducadas,
    no_guardables: contadores.no_guardables,
    escrituras_vistas: contadores.escrituras_vistas,
    sin_retrollamada: contadores.sin_retrollamada,
    errores: contadores.errores,
    vaciados: contadores.vaciados,
    memoria: process.memoryUsage()
  };
}

function validar(cuerpo) {
  if (cuerpo === null || typeof cuerpo !== 'object' || Array.isArray(cuerpo)) {
    return 'el cuerpo debe ser un objeto';
  }
  var claves = Object.keys(cuerpo);
  for (var i = 0; i < claves.length; i++) {
    var k = claves[i], v = cuerpo[k];
    if (k === 'cache' || k === 'registro') {
      if (typeof v !== 'boolean') { return k + ' debe ser booleano'; }
    } else if (k === 'tau_s') {
      if (typeof v !== 'number' || !(v > 0) || v > TAU_MAX_S) { return 'tau_s debe estar en (0, ' + TAU_MAX_S + ']'; }
    } else {
      return 'clave desconocida: ' + k;
    }
  }
  return null;
}

function responder(res, codigo, cuerpo) {
  var texto = JSON.stringify(cuerpo);
  res.writeHead(codigo, {'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(texto)});
  res.end(texto);
}

var control = http.createServer(function (req, res) {
  var trozos = [];
  req.on('data', function (t) { trozos.push(t); });
  req.on('end', function () {
    var ruta = (req.url || '').split('?')[0];
    if (req.method === 'GET' && ruta === '/admin/estado') {
      return responder(res, 200, vista());
    }
    if (req.method === 'GET' && ruta === '/admin/lecturas') {
      return responder(res, 200, {instancia: os.hostname(), lecturas: registro});
    }
    if (req.method === 'POST' && ruta === '/admin/lecturas/vaciar') {
      registro = [];
      return responder(res, 200, vista());
    }
    if (req.method === 'POST' && ruta === '/admin/brazo') {
      var cuerpo;
      try {
        cuerpo = JSON.parse(Buffer.concat(trozos).toString() || '{}');
      } catch (e) {
        return responder(res, 400, {error: 'JSON no válido'});
      }
      var error = validar(cuerpo);
      if (error) {
        return responder(res, 400, {error: error});
      }
      var cambia = ('cache' in cuerpo && cuerpo.cache !== estado.cache) || ('tau_s' in cuerpo && cuerpo.tau_s !== estado.tau_s);
      Object.keys(cuerpo).forEach(function (k) { estado[k] = cuerpo[k]; });
      if (cambia) {
        vaciar();
      }
      return responder(res, 200, vista());
    }
    responder(res, 404, {error: 'ruta desconocida'});
  });
});
control.on('error', function (e) {
  console.error('cache: el punto de control no pudo escuchar en ' + PUERTO + ': ' + e.message);
});
control.listen(PUERTO);
// El punto de control no debe impedir que el proceso termine si la aplicación termina.
control.unref();
