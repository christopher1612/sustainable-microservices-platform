// Pestañas y selector de diagnóstico. Sin JavaScript todo queda visible, en orden.
(function () {
  var doc = document.documentElement;
  doc.classList.add("js");
  var vistas = Array.prototype.slice.call(document.querySelectorAll("section.vista"));
  var enlaces = Array.prototype.slice.call(document.querySelectorAll("nav.pestanas a"));
  var selector = document.getElementById("diagnostico");

  function vistaDe(id) {
    var el = id ? document.getElementById(id) : null;
    while (el && !(el.classList && el.classList.contains("vista"))) el = el.parentNode;
    return el || vistas[0];
  }
  function mostrar(id) {
    var activa = vistaDe(id);
    vistas.forEach(function (v) { v.classList.toggle("activa", v === activa); });
    enlaces.forEach(function (a) { a.setAttribute("aria-current", a.getAttribute("href") === "#" + activa.id ? "true" : "false"); });
    var destino = id ? document.getElementById(id) : null;
    if (destino && destino !== activa) destino.scrollIntoView();
  }
  function elegir(diag) {
    Array.prototype.forEach.call(document.querySelectorAll(".diag"), function (d) {
      d.classList.toggle("activa", d.getAttribute("data-diag") === diag);
    });
  }
  if (selector) {
    selector.addEventListener("change", function () { elegir(selector.value); });
    elegir(selector.value);
  }
  window.addEventListener("hashchange", function () { mostrar(location.hash.slice(1)); });
  // Un enlace a una cifra dentro de otra vista: se abre la de trazabilidad y se resalta la fila.
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest ? ev.target.closest("a.c") : null;
    if (!a) return;
    var fila = document.getElementById(a.getAttribute("href").slice(1));
    if (fila && fila.parentNode) {
      var tr = fila.closest("tr");
      if (tr) { tr.classList.add("resaltada"); setTimeout(function () { tr.classList.remove("resaltada"); }, 2500); }
    }
  });
  mostrar(location.hash.slice(1));
})();
