// Prueba del trazado sin clúster: node prueba_trazas.js  (Node 4.8 o posterior).
//
// Levanta en el mismo proceso un colector Zipkin falso, un servicio «user» falso que
// devuelve las cabeceras B3 recibidas y un front-end mínimo que, como el de Sock Shop,
// lee el cuerpo después de una espera asíncrona (la sesión de Redis) y llama aguas abajo
// desde retrollamadas encadenadas. Comprueba que el span CLIENT es hijo del SERVER, que
// las cabeceras B3 llegan al servicio, que el cuerpo de la petición no se pierde y que
// los bytes se cuentan. Comprueba también las etiquetas del motor: instancia, tamaño contado
// (no de la cabecera), huella SHA-256 tal cual y canónica, Content-Encoding y resolución.
// Imprime un JSON y termina con 0 si todo se cumple.
'use strict';

var http = require('http');
var path = require('path');
var crypto = require('crypto');

process.env.HOSTNAME = 'front-end-prueba-0';
var CUERPO_USUARIO = JSON.stringify({id: '57a98d98e4b00679b4a830af', nombre: 'carga', tag: ['b', 'a']});
var CANONICO_USUARIO = JSON.stringify({id: '57a98d98e4b00679b4a830af', nombre: 'carga', tag: ['a', 'b']});
function sha(texto) { return crypto.createHash('sha256').update(texto, 'utf8').digest('hex'); }

var recibidos = [];
var colector = http.createServer(function (req, res) {
  var trozos = [];
  req.on('data', function (t) { trozos.push(t); });
  req.on('end', function () {
    JSON.parse(Buffer.concat(trozos).toString()).forEach(function (s) { recibidos.push(s); });
    res.writeHead(202);
    res.end();
  });
});

colector.listen(0, '127.0.0.1', function () {
  process.env.TRAZAS_ZIPKIN = 'http://127.0.0.1:' + colector.address().port + '/api/v2/spans';
  var trazas = require(path.join(__dirname, 'trazas.js'));
  var cabecerasVistas = null;

  var usuario = http.createServer(function (req, res) {
    cabecerasVistas = req.headers;
    var cuerpo = CUERPO_USUARIO;
    res.writeHead(200, {'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(cuerpo)});
    // En dos trozos, para que la huella incremental se compruebe sobre más de un 'data'.
    res.write(cuerpo.slice(0, 10));
    res.end(cuerpo.slice(10));
  });

  var respuestaFront = null;
  usuario.listen(0, '127.0.0.1', function () {
    var puertoUsuario = usuario.address().port;
    var front = http.createServer(function (req, res) {
      // Como express-session con Redis: el cuerpo se lee después de una espera asíncrona.
      setTimeout(function () {
        var trozos = [];
        req.on('data', function (t) { trozos.push(t); });
        req.on('end', function () {
          var leido = Buffer.concat(trozos).toString();
          setImmediate(function () {
            var salida = http.request({hostname: '127.0.0.1', port: puertoUsuario, path: '/customers/57a98d98e4b00679b4a830af', method: 'GET'}, function (r) {
              var resp = [];
              r.on('data', function (t) { resp.push(t); });
              r.on('end', function () {
                var cuerpo = JSON.stringify({leido: leido, aguas_abajo: Buffer.concat(resp).toString().length});
                // Sin Content-Length y en dos escrituras: el tamaño del SERVER se cuenta.
                res.writeHead(201, {'Content-Type': 'application/json'});
                res.write(cuerpo.slice(0, 5));
                res.end(cuerpo.slice(5));
                respuestaFront = cuerpo;
              });
            });
            salida.end();
          });
        });
      }, 30);
    });

    front.listen(0, '127.0.0.1', function () {
      var enviado = JSON.stringify({id: '03fef6ac-1896-4ce8-bd69-b798f85c6e0b', quantity: 1});
      var peticion = http.request({hostname: '127.0.0.1', port: front.address().port, path: '/cart?x=1', method: 'POST',
        headers: {'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(enviado)}}, function (r) {
        var trozos = [];
        r.on('data', function (t) { trozos.push(t); });
        r.on('end', function () {
          var respuesta = JSON.parse(Buffer.concat(trozos).toString());
          setTimeout(function () {
            trazas.enviar();
            setTimeout(function () { verificar(respuesta, enviado, cabecerasVistas, trazas, respuestaFront); }, 300);
          }, 50);
        });
      });
      peticion.end(enviado);
    });
  });
});

function verificar(respuesta, enviado, cabeceras, trazas, respuestaFront) {
  var propios = recibidos.filter(function (s) { return s.name !== 'POST /api/v2/spans'; });
  var servidor = propios.filter(function (s) { return s.kind === 'SERVER' && s.localEndpoint.serviceName === 'front-end' && s.name === 'POST /cart'; })[0];
  var cliente = propios.filter(function (s) { return s.kind === 'CLIENT'; })[0];
  var fallos = [];
  function exigir(cond, texto) { if (!cond) { fallos.push(texto); } }
  exigir(respuesta.leido === enviado, 'el cuerpo de la petición se perdió o cambió');
  exigir(!!servidor, 'no hay span SERVER de POST /cart');
  exigir(!!cliente, 'no hay span CLIENT');
  if (servidor && cliente) {
    exigir(cliente.traceId === servidor.traceId, 'el CLIENT no está en la traza del SERVER');
    exigir(cliente.parentId === servidor.id, 'el CLIENT no es hijo del SERVER');
    exigir(!servidor.parentId, 'el SERVER de entrada no debería tener padre');
    exigir(cliente.name === 'GET /customers/{id}', 'nombre del CLIENT: ' + cliente.name);
    exigir(cliente.tags['http.url'].indexOf('/customers/57a98d98e4b00679b4a830af') > 0, 'http.url sin la ruta');
    exigir(cliente.tags['http.status_code'] === '200', 'estado del CLIENT');
    exigir(cliente.tags['http.response.size'] === String(respuesta.aguas_abajo), 'bytes de respuesta del CLIENT');
    exigir(cliente.tags['http.request.size'] === '0', 'bytes de petición del CLIENT');
    exigir(servidor.tags['http.request.size'] === String(Buffer.byteLength(enviado)), 'bytes de petición del SERVER');
    exigir(servidor.tags['http.status_code'] === '201', 'estado del SERVER');
    exigir(cliente.timestamp >= servidor.timestamp && cliente.timestamp + cliente.duration <= servidor.timestamp + servidor.duration + 1000,
      'el CLIENT no cae dentro del SERVER');
    exigir(cabeceras && cabeceras['x-b3-traceid'] === servidor.traceId, 'X-B3-TraceId no llegó aguas abajo');
    exigir(cabeceras && cabeceras['x-b3-spanid'] === cliente.id, 'X-B3-SpanId no es el del CLIENT');
    exigir(cabeceras && cabeceras['x-b3-parentspanid'] === servidor.id, 'X-B3-ParentSpanId no es el del SERVER');
    exigir(cabeceras && cabeceras['x-b3-sampled'] === '1', 'X-B3-Sampled');
    exigir(cliente.tags['k8s.pod.name'] === 'front-end-prueba-0' && servidor.tags['k8s.pod.name'] === 'front-end-prueba-0', 'instancia');
    exigir(cliente.tags['trazado.resolucion_us'] === '1' && servidor.tags['trazado.resolucion_us'] === '1', 'resolución declarada');
    exigir(cliente.tags['http.response.hash'] === sha(CUERPO_USUARIO), 'huella del CLIENT');
    exigir(cliente.tags['http.response.hash.canonico'] === sha(CANONICO_USUARIO), 'huella canónica del CLIENT');
    exigir(cliente.tags['http.response.content_encoding'] === 'identity', 'Content-Encoding del CLIENT');
    exigir(!('http.response.content_length' in cliente.tags), 'Content-Length igual a lo contado no se repite');
    exigir(servidor.tags['http.response.size'] === String(Buffer.byteLength(respuestaFront || '')), 'bytes de respuesta del SERVER contados');
    exigir(servidor.tags['http.response.hash'] === sha(respuestaFront || ''), 'huella del SERVER');
    exigir(servidor.tags['http.response.hash.canonico'] === sha(JSON.stringify(trazas.canonico(JSON.parse(respuestaFront || '{}')))), 'huella canónica del SERVER');
    exigir(servidor.tags['http.response.content_encoding'] === 'identity', 'Content-Encoding del SERVER');
  }
  exigir(JSON.stringify(trazas.canonico({b: [3, 1, 2], a: [{y: 1, x: 2}]})) === '{"a":[{"x":2,"y":1}],"b":[1,2,3]}', 'forma canónica');
  exigir(trazas.normalizar('/catalogue/03fef6ac-1896-4ce8-bd69-b798f85c6e0b?x=1') === '/catalogue/{id}', 'normalizar uuid');
  exigir(trazas.normalizar('/customers/57a98d98e4b00679b4a830af/cards') === '/customers/{id}/cards', 'normalizar id de mongo');
  exigir(trazas.normalizar('/') === '/', 'normalizar raíz');
  console.log(JSON.stringify({node: process.version, spans: propios.length, fallos: fallos, estadisticas: trazas.estadisticas}));
  process.exit(fallos.length ? 1 : 0);
}
