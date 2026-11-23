package main

// tesis_catalogo_test.go (thesis, campaign B6): the declared journey with flag
// catalogo_en_proceso. The fakes answer with the real catalogue (package catalogo, which
// catalogo_test.go checks against the real service), so the pages of the untreated and the
// treated frontend can be compared byte for byte; with the flag the frontend makes no call
// to productcatalogservice and the other edges do not change.

import (
	"fmt"
	"testing"
)

func TestTesisCatalogoEnProceso(t *testing.T) {
	tesisConCatalogoReal = true
	defer func() { tesisConCatalogoReal = false; tesisLote.Store(false); tesisCatEnProceso.Store(false) }()
	ts, cont, cerrar := tesisFrontend(t)
	referencia := tesisViaje(t, ts.URL, "0PUK6V6EV0", "1YMWWN1N4O")
	ref := cont.porServicio()
	cerrar()
	for _, lote := range []bool{false, true} {
		tesisLote.Store(lote)
		tesisCatEnProceso.Store(true)
		ts, cont, cerrar := tesisFrontend(t)
		paginas := tesisViaje(t, ts.URL, "0PUK6V6EV0", "1YMWWN1N4O")
		got := cont.porServicio()
		cerrar()
		tesisCatEnProceso.Store(false)
		for i := range referencia {
			if paginas[i] != referencia[i] {
				t.Errorf("lote=%v: page %d differs from the untreated one", lote, i+1)
			}
		}
		esperado := map[string]int{}
		for k, v := range ref {
			if k != "ProductCatalogService" {
				esperado[k] = v
			}
		}
		if fmt.Sprint(got) != fmt.Sprint(esperado) {
			t.Errorf("lote=%v: calls %v, want %v", lote, got, esperado)
		}
		t.Logf("catalogo_en_proceso lote=%v: calls per journey %v (untreated %v)", lote, got, ref)
	}
}
