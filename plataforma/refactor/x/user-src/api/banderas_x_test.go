package api

// Tests of the flagged image (thesis). They run in the Go 1.7 build stage
// (plataforma/refactor/x/user.Dockerfile) with -run X, so a failure stops the build.

import (
	"bytes"
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"github.com/microservices-demo/user/users"
)

func restaurar() {
	aplicarBanderas(map[string]interface{}{"lectura_descartada": true, "proyeccion": false, "relleno_kib": float64(0)})
}

func usuarioPrueba() users.User {
	u := users.New()
	u.FirstName, u.LastName, u.Username, u.UserID = "Carga", "01", "carga-01", "57a98d98e4b00679b4a830af"
	u.Email, u.Password = "x@example.test", "secreto"
	u.AddLinks()
	return u
}

func TestXDefaults(t *testing.T) {
	restaurar()
	e := leerBanderas()
	if !e.LecturaDescartada || e.Proyeccion || e.RellenoKiB != 0 || rellenoActual() != "" {
		t.Fatalf("defaults: %+v", e)
	}
}

func TestXAplicarValida(t *testing.T) {
	defer restaurar()
	e, err := aplicarBanderas(map[string]interface{}{"relleno_kib": float64(16), "proyeccion": true})
	if err != nil || e.RellenoKiB != 16 || !e.Proyeccion || !e.LecturaDescartada {
		t.Fatalf("%+v %v", e, err)
	}
	for _, malo := range []map[string]interface{}{
		{"relleno_kib": float64(8)},
		{"relleno_kib": 4.5},
		{"relleno_kib": "4"},
		{"proyeccion": "true"},
		{"agregacion": true},
		{"lectura_descartada": false, "otra": 1.0},
	} {
		antes := leerBanderas()
		if _, err := aplicarBanderas(malo); err == nil {
			t.Errorf("accepted %v", malo)
		}
		if leerBanderas() != antes {
			t.Errorf("partial change with %v", malo)
		}
	}
}

func TestXRellenoDeterminista(t *testing.T) {
	for kib := range dosisRelleno {
		r := rellenos[kib]
		if len(r) != kib*1024 {
			t.Errorf("%d KiB: %d bytes", kib, len(r))
		}
		if kib > 0 && (r[0] != 'a' || r[26] != 'a' || r[25] != 'z') {
			t.Errorf("%d KiB: pattern", kib)
		}
		if again := construirRellenos()[kib]; again != r {
			t.Errorf("%d KiB: not deterministic", kib)
		}
	}
}

func codificar(t *testing.T, v interface{}) []byte {
	rec := httptest.NewRecorder()
	if err := encodeResponse(context.Background(), rec, v); err != nil {
		t.Fatal(err)
	}
	return rec.Body.Bytes()
}

func TestXRellenoSoloAnade(t *testing.T) {
	u := usuarioPrueba()
	base := codificar(t, u)
	con := codificar(t, usuarioConRelleno{User: u, Relleno: rellenos[4]})
	extra := len(`,"relleno":""`) + 4096
	if len(con)-len(base) != extra {
		t.Fatalf("padding adds %d bytes, want %d", len(con)-len(base), extra)
	}
	if !bytes.Equal(bytes.TrimSuffix(base, []byte("}\n")), con[:len(base)-2]) {
		t.Fatalf("prefix differs:\n%s\n%s", base, con[:len(base)])
	}
	var doc map[string]interface{}
	if err := json.Unmarshal(con, &doc); err != nil {
		t.Fatal(err)
	}
	if _, ok := doc["-"]; ok {
		t.Fatal("embedding exposed the addresses or cards")
	}
}

func TestXProyeccion(t *testing.T) {
	u := usuarioPrueba()
	got := string(proyectarUsuario(u, []string{"firstName", "lastName", "username", "nada", "firstName"}))
	want := `{"firstName":"Carga","lastName":"01","username":"carga-01","_links":{"self":{"href":"` +
		u.Links["self"].Valor() + `"}}}` + "\n"
	if got != want {
		t.Fatalf("got  %q\nwant %q", got, want)
	}
	var full, proj map[string]interface{}
	json.Unmarshal(codificar(t, u), &full)
	json.Unmarshal([]byte(got), &proj)
	for _, k := range []string{"firstName", "lastName", "username"} {
		if full[k] != proj[k] {
			t.Errorf("%s: %v vs %v", k, full[k], proj[k])
		}
	}
	selfFull := full["_links"].(map[string]interface{})["self"]
	selfProj := proj["_links"].(map[string]interface{})["self"]
	if !jsonIgual(selfFull, selfProj) {
		t.Errorf("self link: %v vs %v", selfFull, selfProj)
	}
	a := users.Address{Street: "Carga", Number: "1", Country: "EC", City: "Cuenca", PostCode: "010101", ID: "57a98d98e4b00679b4a830b0"}
	a.AddLinks()
	if s := string(proyectarDireccion(a, parseCampos("number,street,city,postcode,country"))); !strings.HasPrefix(s, `{"number":"1","street":"Carga","city":"Cuenca","postcode":"010101","country":"EC","_links":{"self":`) {
		t.Errorf("address: %s", s)
	}
	c := users.Card{LongNum: "4242424242424242", Expires: "12/99", CCV: "123", ID: "57a98d98e4b00679b4a830b1"}
	c.AddLinks()
	if s := string(proyectarTarjeta(c, parseCampos(" longNum, expires ,ccv,"))); !strings.HasPrefix(s, `{"longNum":"4242424242424242","expires":"12/99","ccv":"123","_links":{"self":`) {
		t.Errorf("card: %s", s)
	}
}

func jsonIgual(a, b interface{}) bool {
	x, _ := json.Marshal(a)
	y, _ := json.Marshal(b)
	return bytes.Equal(x, y)
}

func decodificar(t *testing.T, ruta, accept string) GetRequest {
	r, _ := http.NewRequest("GET", ruta, nil)
	if accept != "" {
		r.Header.Set("Accept", accept)
	}
	g, err := decodeGetRequest(context.Background(), r)
	if err != nil {
		t.Fatal(err)
	}
	return g.(GetRequest)
}

func TestXDecodePorDefectoIgnoraTodo(t *testing.T) {
	restaurar()
	g := decodificar(t, "/customers/abc?campos=firstName", "application/hal+json")
	if g.Campos != nil || g.Relleno != "" || g.ID != "abc" || g.Attr != "" {
		t.Fatalf("%+v", g)
	}
}

func TestXDecodeConBanderas(t *testing.T) {
	defer restaurar()
	aplicarBanderas(map[string]interface{}{"proyeccion": true, "relleno_kib": float64(4)})
	g := decodificar(t, "/customers/abc?campos=firstName,lastName", "application/hal+json")
	if len(g.Campos) != 2 || len(g.Relleno) != 4096 {
		t.Fatalf("orders read: campos %v, padding %d bytes", g.Campos, len(g.Relleno))
	}
	if g := decodificar(t, "/customers/abc", ""); g.Relleno != "" || g.Campos != nil {
		t.Fatal("front-end read (no Accept) got padding or projection")
	}
	if g := decodificar(t, "/customers/abc/addresses?campos=street", "application/hal+json"); g.Relleno != "" || g.Campos != nil {
		t.Fatal("attribute read got padding or projection")
	}
}

func TestXControl(t *testing.T) {
	defer restaurar()
	rec := httptest.NewRecorder()
	req, _ := http.NewRequest("POST", "/admin/brazo", strings.NewReader(`{"lectura_descartada":false,"relleno_kib":64}`))
	manejarBrazo(rec, req)
	if rec.Code != 200 || strings.TrimSpace(rec.Body.String()) != `{"lectura_descartada":false,"proyeccion":false,"relleno_kib":64}` {
		t.Fatalf("%d %s", rec.Code, rec.Body.String())
	}
	rec = httptest.NewRecorder()
	req, _ = http.NewRequest("POST", "/admin/brazo", strings.NewReader(`{"relleno_kib":3}`))
	manejarBrazo(rec, req)
	if rec.Code != 400 {
		t.Fatalf("bad dose accepted: %d", rec.Code)
	}
	rec = httptest.NewRecorder()
	req, _ = http.NewRequest("GET", "/admin/estado", nil)
	manejarEstado(rec, req)
	if strings.TrimSpace(rec.Body.String()) != `{"lectura_descartada":false,"proyeccion":false,"relleno_kib":64}` {
		t.Fatalf("estado: %s", rec.Body.String())
	}
}

// S6: the aggregated read carries the same padding as the separate customer read
// (13 + 1024*relleno_kib bytes more), and leaves it out only when orders declares its
// fields (?campos=...) and the flag proyeccion is on.
func TestXCheckoutRelleno(t *testing.T) {
	defer restaurar()
	relleno := func(ruta string) int {
		r, _ := http.NewRequest("GET", ruta, nil)
		g, err := decodeCheckoutRequest(context.Background(), r)
		if err != nil {
			t.Fatal(err)
		}
		return len(g.(checkoutRequest).Relleno)
	}
	sin := "/customers/abc/checkout?addressId=a&cardId=c"
	con := sin + "&campos=firstName,lastName,username"
	aplicarBanderas(map[string]interface{}{"relleno_kib": float64(16)})
	if relleno(sin) != 16384 || relleno(con) != 16384 {
		t.Fatalf("padding without proyeccion: %d, %d", relleno(sin), relleno(con))
	}
	aplicarBanderas(map[string]interface{}{"proyeccion": true})
	if relleno(sin) != 16384 || relleno(con) != 0 {
		t.Fatalf("padding with proyeccion: %d without campos, %d with campos", relleno(sin), relleno(con))
	}
	aplicarBanderas(map[string]interface{}{"relleno_kib": float64(0)})
	if relleno(sin) != 0 || relleno(con) != 0 {
		t.Fatal("padding with relleno_kib 0")
	}
	cliente := checkoutCustomer{ID: "57a98d98e4b00679b4a830af", FirstName: "Carga", LastName: "01", Username: "carga-01"}
	base := codificar(t, checkoutResponse{Customer: cliente})
	for _, kib := range []int{4, 16, 64} {
		n := codificar(t, checkoutResponse{Customer: checkoutCustomerRelleno{cliente, rellenos[kib]}})
		if len(n)-len(base) != len(`,"relleno":""`)+1024*kib {
			t.Fatalf("aggregated read with %d KiB: %d bytes more", kib, len(n)-len(base))
		}
	}
}
