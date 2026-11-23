package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func tesisPeticion(t *testing.T, metodo, ruta, cuerpo string) (int, map[string]interface{}) {
	t.Helper()
	rec := httptest.NewRecorder()
	tesisMuxAdmin().ServeHTTP(rec, httptest.NewRequest(metodo, ruta, strings.NewReader(cuerpo)))
	out := map[string]interface{}{}
	json.Unmarshal(rec.Body.Bytes(), &out)
	return rec.Code, out
}

func TestTesisBanderas(t *testing.T) {
	defer func() { tesisLote.Store(false); tesisDivisas.Store(false); tesisDivisasFija = false }()
	tesisLote.Store(false)
	tesisDivisas.Store(false)
	if c, e := tesisPeticion(t, http.MethodGet, "/admin/estado", ""); c != 200 || e["lote"] != false || e["divisas_en_proceso"] != false {
		t.Fatalf("default state: %d %v", c, e)
	}
	if c, e := tesisPeticion(t, http.MethodPost, "/admin/brazo", `{"lote":true}`); c != 200 || e["lote"] != true || !conLote() {
		t.Fatalf("lote on: %d %v", c, e)
	}
	// One bad change rejects the whole request and changes nothing.
	if c, _ := tesisPeticion(t, http.MethodPost, "/admin/brazo", `{"divisas_en_proceso":true,"otra":1}`); c != 400 || conDivisasEnProceso() {
		t.Fatalf("unknown flag accepted: %d", c)
	}
	if c, _ := tesisPeticion(t, http.MethodPost, "/admin/brazo", `{"lote":"si"}`); c != 400 || !conLote() {
		t.Fatalf("bad value accepted: %d", c)
	}
	if c, _ := tesisPeticion(t, http.MethodGet, "/admin/brazo", ""); c != 405 {
		t.Fatalf("GET on brazo: %d", c)
	}
	tesisDivisasFija = true
	tesisDivisas.Store(true)
	if c, _ := tesisPeticion(t, http.MethodPost, "/admin/brazo", `{"divisas_en_proceso":false}`); c != 400 || !conDivisasEnProceso() {
		t.Fatalf("fixed flag changed: %d", c)
	}
	if c, e := tesisPeticion(t, http.MethodPost, "/admin/brazo", `{"divisas_en_proceso":true,"lote":false}`); c != 200 || e["lote"] != false {
		t.Fatalf("fixed flag, same value: %d %v", c, e)
	}
}

func TestTesisLlamadas(t *testing.T) {
	tesisContar("/hipstershop.ProductCatalogService/GetProduct")
	tesisContar("/hipstershop.ProductCatalogService/GetProduct")
	tesisContar("/hipstershop.CurrencyService/Convert")
	c, e := tesisPeticion(t, http.MethodGet, "/admin/llamadas", "")
	if c != 200 {
		t.Fatal(c)
	}
	ps := e["por_servicio"].(map[string]interface{})
	if ps["productcatalogservice"].(float64) < 2 || ps["currencyservice"].(float64) < 1 {
		t.Fatalf("%v", e)
	}
	if tesisServicioDe("/opentelemetry.proto.collector.trace.v1.TraceService/Export") != "traceservice" {
		t.Fatal("service name")
	}
}
