package main

// tesis_cache_test.go (thesis, campaign B4): the cache of tesis_cache.go on the declared
// journey of tesis_viaje_test.go. With the cache on, every page of two journeys in a row
// must be the one of the untreated frontend, byte for byte once ids are masked, and the
// second journey (warm cache, entries alive) must make no call to productcatalogservice
// (and none to GetSupportedCurrencies with cache_divisas); the other edges do not change.

import (
	"fmt"
	"net/http"
	"testing"
	"time"
)

func tesisInstantanea(c *tesisContador) map[string]int {
	c.mu.Lock()
	defer c.mu.Unlock()
	out := map[string]int{}
	for k, v := range c.n {
		out[k] = v
	}
	return out
}

func tesisDiferencia(a, b map[string]int) map[string]int {
	out := map[string]int{}
	for k, v := range b {
		if d := v - a[k]; d != 0 {
			out[k] = d
		}
	}
	return out
}

func tesisPorServicioDe(m map[string]int) map[string]int {
	out := map[string]int{}
	for k, v := range m {
		out[tesisServicioDe(k)] += v
	}
	return out
}

func tesisCacheReiniciar(catalogo, divisas bool) {
	tesisCacheAplicar(map[string]interface{}{"cache_catalogo": catalogo, "cache_divisas": divisas,
		"cache_ttl_s": 300.0, "cache_max": 64.0})
}

func TestTesisCacheViajeEquivalencia(t *testing.T) {
	defer func() { tesisLote.Store(false); tesisDivisas.Store(false); tesisCacheReiniciar(false, false) }()
	tesisCacheReiniciar(false, false)
	ts, _, cerrar := tesisFrontend(t)
	referencia := tesisViaje(t, ts.URL, "0PUK6V6EV0", "1YMWWN1N4O")
	cerrar()

	const pcat = "/hipstershop.ProductCatalogService/"
	const gsc = "/hipstershop.CurrencyService/GetSupportedCurrencies"
	casos := []struct{ catalogo, divisas, lote bool }{
		{true, false, false}, {true, true, false}, {false, true, false}, {true, false, true}, {true, true, true},
	}
	for _, c := range casos {
		nombre := fmt.Sprintf("cache_catalogo=%v cache_divisas=%v lote=%v", c.catalogo, c.divisas, c.lote)
		tesisLote.Store(c.lote)
		tesisCacheReiniciar(c.catalogo, c.divisas)
		ts, cont, cerrar := tesisFrontend(t)
		c0 := tesisInstantanea(cont)
		p1 := tesisViaje(t, ts.URL, "0PUK6V6EV0", "1YMWWN1N4O")
		c1 := tesisInstantanea(cont)
		p2 := tesisViaje(t, ts.URL, "0PUK6V6EV0", "1YMWWN1N4O")
		c2 := tesisInstantanea(cont)
		cerrar()
		primero, segundo := tesisDiferencia(c0, c1), tesisDiferencia(c1, c2)
		for i := range referencia {
			if p1[i] != referencia[i] || p2[i] != referencia[i] {
				t.Errorf("%s: page %d differs from the untreated one", nombre, i+1)
			}
		}
		for m, n := range segundo {
			catalogo := len(m) > len(pcat) && m[:len(pcat)] == pcat
			if (c.catalogo && catalogo) || (c.divisas && m == gsc) {
				t.Errorf("%s: second journey still calls %s %d times", nombre, m, n)
			}
		}
		if !c.catalogo && segundo[pcat+"GetProduct"] == 0 {
			t.Errorf("%s: GetProduct cached without cache_catalogo", nombre)
		}
		if !c.divisas && segundo[gsc] == 0 {
			t.Errorf("%s: GetSupportedCurrencies cached without cache_divisas", nombre)
		}
		t.Logf("%s: first journey %v; second journey %v; by service %v", nombre, primero, segundo, tesisPorServicioDe(segundo))
	}
}

func TestTesisCacheCaducidadYTope(t *testing.T) {
	ahora := time.Unix(1_000_000, 0)
	tesisReloj = func() time.Time { return ahora }
	defer func() { tesisReloj = time.Now; tesisCacheReiniciar(false, false) }()
	tesisCacheAplicar(map[string]interface{}{"cache_ttl_s": 10.0, "cache_max": 2.0})
	cl := tesisCache.clases[tesisClaseProd]
	a0, f0, e0, d0 := cl.aciertos.Load(), cl.fallos.Load(), tesisCache.expirados.Load(), tesisCache.desalojos.Load()
	if _, ok := tesisCache.leer(tesisClaseProd, "a"); ok {
		t.Fatal("hit on an empty cache")
	}
	tesisCache.guardar("a", 1)
	ahora = ahora.Add(5 * time.Second)
	tesisCache.guardar("b", 2)
	if v, ok := tesisCache.leer(tesisClaseProd, "a"); !ok || v.(int) != 1 {
		t.Fatal("miss on a live entry")
	}
	ahora = ahora.Add(6 * time.Second) // a is 11 s old, b 6 s
	if _, ok := tesisCache.leer(tesisClaseProd, "a"); ok {
		t.Fatal("hit on an expired entry")
	}
	tesisCache.guardar("a", 3) // a again (b is the oldest now)
	tesisCache.guardar("c", 4) // beyond cache_max: evicts b
	if _, ok := tesisCache.leer(tesisClaseProd, "b"); ok {
		t.Fatal("the oldest entry was not evicted")
	}
	if v, ok := tesisCache.leer(tesisClaseProd, "a"); !ok || v.(int) != 3 {
		t.Fatal("a lost")
	}
	if a, f, e, d := cl.aciertos.Load()-a0, cl.fallos.Load()-f0, tesisCache.expirados.Load()-e0, tesisCache.desalojos.Load()-d0; a != 2 || f != 3 || e != 1 || d != 1 {
		t.Fatalf("counters: hits %d misses %d expired %d evicted %d", a, f, e, d)
	}
}

func TestTesisCacheBanderas(t *testing.T) {
	defer tesisCacheReiniciar(false, false)
	tesisCacheReiniciar(false, false)
	c, e := tesisPeticion(t, http.MethodGet, "/admin/estado", "")
	if c != 200 || e["cache_catalogo"] != false || e["cache_divisas"] != false || e["cache_ttl_s"].(float64) != 300 || e["cache"] == nil {
		t.Fatalf("default state: %d %v", c, e)
	}
	tesisCache.guardar("x", 1)
	c, e = tesisPeticion(t, http.MethodPost, "/admin/brazo", `{"cache_catalogo":true,"cache_ttl_s":60,"cache_max":16,"lote":false}`)
	if c != 200 || !conCacheCatalogo() || e["cache_ttl_s"].(float64) != 60 || e["cache_max"].(float64) != 16 {
		t.Fatalf("cache on: %d %v", c, e)
	}
	if n := e["cache"].(map[string]interface{})["entradas"].(float64); n != 0 {
		t.Fatalf("the change did not empty the cache: %v entries", n)
	}
	for _, malo := range []string{`{"cache_catalogo":"si"}`, `{"cache_ttl_s":0}`, `{"cache_max":2.5}`, `{"cache_max":0}`, `{"cache_divisas":true,"otra":1}`} {
		if c, _ := tesisPeticion(t, http.MethodPost, "/admin/brazo", malo); c != 400 {
			t.Fatalf("%s accepted: %d", malo, c)
		}
	}
	if conCacheDivisas() || !conCacheCatalogo() {
		t.Fatal("a rejected request changed a flag")
	}
}
