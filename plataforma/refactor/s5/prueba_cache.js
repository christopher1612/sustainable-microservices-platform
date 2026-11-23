// Prueba de la caché sin clúster, dentro de la imagen del front-end (Node 4.8 y su `request`):
//
//   CACHE_ANFITRIONES=127.0.0.1 CACHE_PUERTO=18090 NODE_PATH=/usr/src/app/node_modules \
//     node -r /cache/cache.js /cache/prueba_cache.js
//
// Levanta un catalogue falso que cuenta las peticiones y responde con un cuerpo que cambia en
// cada petición. Comprueba: apagada, cada lectura llega al proveedor; encendida, la segunda
// lectura de la misma clave (también con los parámetros en otro orden y por request.get) no
// llega y devuelve el mismo código y cuerpo, la entrada caduca a tau_s, el acierto conserva el
// dominio activo, las escrituras y las imágenes pasan sin cachear, una bandera no admitida se
// rechaza sin cambiar nada y apagar vacía la caché. Imprime un JSON y termina con 0 si todo se cumple.
'use strict';

var http = require('http');
var domain = require('domain');
var request = require('request');

var PUERTO_CONTROL = parseInt(process.env.CACHE_PUERTO || '8090', 10);
var llegadas = [];
var fallos = [];
var n = 0;

function comprobar(cond, texto) {
  if (!cond) { fallos.push(texto); }
}

var proveedor = http.createServer(function (req, res) {
  n += 1;
  llegadas.push(req.method + ' ' + req.url);
  var cuerpo = JSON.stringify({ruta: req.url, n: n});
  res.writeHead(200, {'Content-Type': 'application/json', 'X-N': String(n)});
  res.end(cuerpo);
});

function control(metodo, ruta, cuerpo, hecho) {
  var datos = cuerpo === undefined ? '' : JSON.stringify(cuerpo);
  var req = http.request({host: '127.0.0.1', port: PUERTO_CONTROL, method: metodo, path: ruta,
                          headers: {'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(datos)}}, function (res) {
    var trozos = [];
    res.on('data', function (t) { trozos.push(t); });
    res.on('end', function () { hecho(res.statusCode, JSON.parse(Buffer.concat(trozos).toString())); });
  });
  req.end(datos);
}

function pasos(lista, fin) {
  var i = 0;
  (function siguiente() {
    if (i >= lista.length) { return fin(); }
    lista[i++](siguiente);
  })();
}

proveedor.listen(0, '127.0.0.1', function () {
  var base = 'http://127.0.0.1:' + proveedor.address().port;
  var r1, r2;
  pasos([
    function (s) { request(base + '/catalogue', function (e, res, b) { r1 = b; s(); }); },
    function (s) { request(base + '/catalogue', function (e, res, b) { r2 = b; s(); }); },
    function (s) {
      comprobar(n === 2 && r1 !== r2, 'apagada: cada lectura debe llegar al proveedor');
      control('POST', '/admin/brazo', {cache: true, tau_s: 0.5}, function (c, e) {
        comprobar(c === 200 && e.cache === true && e.tau_s === 0.5, 'encender: ' + c + ' ' + JSON.stringify(e));
        s();
      });
    },
    function (s) { request(base + '/catalogue?b=2&a=1', function (e, res, b) { r1 = b; s(); }); },
    function (s) {
      request.get(base + '/catalogue?a=1&b=2', function (e, res, b) {
        comprobar(!e && res.statusCode === 200 && b === r1 && res.headers['x-n'] === String(n), 'acierto con la consulta reordenada');
        comprobar(n === 3, 'el acierto no debe llegar al proveedor (n=' + n + ')');
        s();
      });
    },
    function (s) {
      var d = domain.create();
      d.run(function () {
        request(base + '/catalogue?a=1&b=2', function () {
          comprobar(process.domain === d, 'el acierto debe conservar el dominio activo');
          s();
        });
      });
    },
    function (s) { setTimeout(s, 600); },
    function (s) {
      request(base + '/catalogue?a=1&b=2', function (e, res, b) {
        comprobar(n === 4 && b !== r1, 'la entrada debe caducar a tau_s');
        s();
      });
    },
    function (s) {
      request({uri: base + '/catalogue', method: 'POST', json: true, body: {}}, function () {
        request({uri: base + '/catalogue', method: 'POST', json: true, body: {}}, function () {
          comprobar(n === 6, 'las escrituras no se cachean');
          s();
        });
      });
    },
    function (s) {
      request.get(base + '/catalogue/images/x.jpg', function () {
        request.get(base + '/catalogue/images/x.jpg', function () {
          comprobar(n === 8, 'las imágenes no se cachean');
          s();
        });
      });
    },
    function (s) {
      control('POST', '/admin/brazo', {cache: 'si'}, function (c1) {
        control('POST', '/admin/brazo', {magia: 1}, function (c2) {
          control('GET', '/admin/estado', undefined, function (c3, e) {
            comprobar(c1 === 400 && c2 === 400 && e.cache === true && e.tau_s === 0.5, 'banderas no admitidas');
            comprobar(e.lecturas === 6 && e.aciertos === 2 && e.al_proveedor === 4 && e.escrituras_vistas === 2,
                      'contadores: ' + JSON.stringify(e));
            comprobar(e.entradas === 1 && e.bytes_guardados > 0, 'entradas: ' + e.entradas);
            s();
          });
        });
      });
    },
    function (s) {
      control('POST', '/admin/brazo', {cache: false}, function (c, e) {
        comprobar(c === 200 && e.cache === false && e.entradas === 0 && e.bytes_guardados === 0, 'apagar vacía la caché');
        s();
      });
    }
  ], function () {
    console.log(JSON.stringify({ok: fallos.length === 0, fallos: fallos, llegadas: llegadas}, null, 1));
    proveedor.close();
    process.exit(fallos.length ? 1 : 0);
  });
});
