package divisas

import (
	"compress/gzip"
	"encoding/json"
	"math"
	"os"
	"testing"
)

// The answers of the real currencyservice for the fixed amounts of the oracle
// (tesis_oraculo -muestra), replayed without Node.
func TestMuestraDelOraculo(t *testing.T) {
	f, err := os.Open("testdata/oraculo.json.gz")
	if err != nil {
		t.Fatalf("missing oracle sample: %v", err)
	}
	defer f.Close()
	gz, err := gzip.NewReader(f)
	if err != nil {
		t.Fatal(err)
	}
	var m struct {
		Gsc   []string `json:"gsc"`
		Filas []struct {
			De, A  string
			U      int64
			N      int32
			RU     int64
			RN     int32
		} `json:"filas"`
	}
	if err := json.NewDecoder(gz).Decode(&m); err != nil {
		t.Fatal(err)
	}
	if len(m.Filas) == 0 {
		t.Fatal("empty oracle sample")
	}
	cod := Codigos()
	if len(cod) != len(m.Gsc) {
		t.Fatalf("codes: %d, service %d", len(cod), len(m.Gsc))
	}
	for i := range cod {
		if cod[i] != m.Gsc[i] {
			t.Fatalf("code %d: %s, service %s", i, cod[i], m.Gsc[i])
		}
	}
	for _, r := range m.Filas {
		u, n := Convertir(r.U, r.N, r.De, r.A)
		if u != r.RU || n != r.RN {
			t.Fatalf("%d.%09d %s->%s: port %d.%09d, service %d.%09d", r.U, r.N, r.De, r.A, u, n, r.RU, r.RN)
		}
	}
	t.Logf("%d answers of the service replayed", len(m.Filas))
}

func TestRedondeoJS(t *testing.T) {
	casos := map[float64]float64{0.5: 1, 1.5: 2, 2.5: 3, -0.5: 0, -1.5: -1, 0.49999999999999994: 0, 4503599627370495.5: 4503599627370496}
	for x, want := range casos {
		if got := redondearJS(x); got != want {
			t.Errorf("Math.round(%v) = %v, want %v", x, got, want)
		}
	}
}

func TestConversionesEnteras(t *testing.T) {
	if aInt64JS(math.NaN()) != 0 || aInt64JS(1e300) != math.MaxInt64 || aInt64JS(-1e300) != math.MinInt64 {
		t.Error("int64 saturation")
	}
	if aInt64JS(-5) != -5 || aInt64JS(123456789012) != 123456789012 {
		t.Error("int64 exact values")
	}
	if aInt32JS(math.NaN()) != 0 || aInt32JS(math.Inf(1)) != 0 || aInt32JS(4294967297) != 1 || aInt32JS(-1) != -1 {
		t.Error("ToInt32")
	}
}

func TestIdentidadUSD(t *testing.T) {
	for _, p := range [][2]int64{{19, 990000000}, {18, 990000000}, {109, 990000000}, {89, 990000000},
		{24, 990000000}, {18, 490000000}, {5, 490000000}, {8, 990000000}} {
		u, n := Convertir(p[0], int32(p[1]), "USD", "USD")
		if u != p[0] || int64(n) != p[1] {
			t.Errorf("USD->USD %v -> %d.%09d", p, u, n)
		}
	}
}

func TestCodigoDesconocido(t *testing.T) {
	if u, n := Convertir(10, 0, "USD", "XXX"); u != 0 || n != 0 {
		t.Errorf("unknown target: %d %d", u, n)
	}
	if len(Codigos()) != 33 {
		t.Errorf("codes: %d", len(Codigos()))
	}
}
