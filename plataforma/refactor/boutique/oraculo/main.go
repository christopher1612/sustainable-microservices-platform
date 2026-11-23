// Command tesis_oraculo is the equivalence oracle of the thesis treatment B3: it asks
// the real currencyservice (Node, the image of the Online Boutique tag) for every
// conversion of a grid and compares each answer, field by field, with the in-process
// port (package divisas). It is compiled inside the frontend module (it needs its
// genproto) and is not part of the frontend binary.
//
//	tesis_oraculo -addr HOST:7000 -semilla 20261114 -aleatorios 150 \
//	    -resumen oraculo.json -muestra divisas/testdata/oraculo.json.gz
//
// Grid: every pair (from, to) over the 33 codes of the table plus one unknown code
// (XXX), times the amounts: the 8 distinct catalogue prices (8.99 is also the shipping cost), edge
// amounts and `aleatorios` amounts drawn with the seed (half uniform below 1000 units,
// half log-uniform up to 10^12 units; nanos uniform). GetSupportedCurrencies is
// compared too. The summary gives the counts, every mismatch (at most 50) and the
// SHA-256 of all the service answers in grid order; the sample file keeps the answers
// for the fixed amounts, which the unit test of package divisas replays without Node.
package main

import (
	"compress/gzip"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"math"
	"math/rand"
	"os"
	"sync"
	"time"

	"github.com/GoogleCloudPlatform/microservices-demo/src/frontend/divisas"
	pb "github.com/GoogleCloudPlatform/microservices-demo/src/frontend/genproto"
	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"
)

type importe struct {
	Units int64 `json:"u"`
	Nanos int32 `json:"n"`
	Fijo  bool  `json:"-"`
}

type caso struct {
	De, A string
	Imp   importe
}

type respuesta struct {
	Units int64
	Nanos int32
	Code  string
	Err   string
}

// Fixed amounts: catalogue prices (products.json of v0.10.7), shipping and edges.
var fijos = []importe{
	{19, 990000000, true}, {18, 990000000, true}, {109, 990000000, true}, {89, 990000000, true},
	{24, 990000000, true}, {18, 490000000, true}, {5, 490000000, true}, {8, 990000000, true}, // the distinct catalogue prices (8.99 is also the shipping quote)
	{0, 0, true}, {0, 1, true}, {0, 999999999, true}, {1, 0, true}, {0, 500000000, true},
	{1000000000, 999999999, true}, {123456789012, 500000000, true},
}

func importes(semilla int64, n int) []importe {
	out := append([]importe{}, fijos...)
	rng := rand.New(rand.NewSource(semilla))
	for i := 0; i < n; i++ {
		var u int64
		if i%2 == 0 {
			u = rng.Int63n(1000)
		} else {
			u = int64(math.Pow(10, rng.Float64()*12))
		}
		out = append(out, importe{u, int32(rng.Int63n(1000000000)), false})
	}
	return out
}

func main() {
	addr := flag.String("addr", "localhost:7000", "currencyservice address")
	semilla := flag.Int64("semilla", 20261114, "seed of the random amounts")
	n := flag.Int("aleatorios", 150, "random amounts")
	hilos := flag.Int("hilos", 8, "concurrent calls")
	resumen := flag.String("resumen", "", "summary JSON (stdout if empty)")
	muestra := flag.String("muestra", "", "gzip JSON with the answers for the fixed amounts")
	flag.Parse()

	conn, err := grpc.NewClient(*addr, grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
	defer conn.Close()
	cli := pb.NewCurrencyServiceClient(conn)
	ctx := context.Background()

	var gsc *pb.GetSupportedCurrenciesResponse
	for intento := 0; ; intento++ {
		c, cancel := context.WithTimeout(ctx, 5*time.Second)
		gsc, err = cli.GetSupportedCurrencies(c, &pb.Empty{})
		cancel()
		if err == nil || intento == 30 {
			break
		}
		time.Sleep(time.Second)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, "GetSupportedCurrencies:", err)
		os.Exit(2)
	}
	codigosServicio := gsc.GetCurrencyCodes()
	codigosPuerto := divisas.Codigos()
	gscIgual := fmt.Sprint(codigosServicio) == fmt.Sprint(codigosPuerto)

	codigos := append(append([]string{}, codigosServicio...), "XXX")
	imps := importes(*semilla, *n)
	var casos []caso
	for _, de := range codigos {
		for _, a := range codigos {
			for _, imp := range imps {
				casos = append(casos, caso{de, a, imp})
			}
		}
	}
	resp := make([]respuesta, len(casos))
	var wg sync.WaitGroup
	trabajo := make(chan int)
	for h := 0; h < *hilos; h++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for i := range trabajo {
				c := casos[i]
				r, err := cli.Convert(ctx, &pb.CurrencyConversionRequest{
					From:   &pb.Money{CurrencyCode: c.De, Units: c.Imp.Units, Nanos: c.Imp.Nanos},
					ToCode: c.A})
				if err != nil {
					resp[i] = respuesta{Err: err.Error()}
					continue
				}
				resp[i] = respuesta{r.GetUnits(), r.GetNanos(), r.GetCurrencyCode(), ""}
			}
		}()
	}
	t0 := time.Now()
	for i := range casos {
		trabajo <- i
	}
	close(trabajo)
	wg.Wait()

	h := sha256.New()
	var distintos []map[string]interface{}
	errores, iguales := 0, 0
	type fila struct {
		De    string `json:"de"`
		A     string `json:"a"`
		U     int64  `json:"u"`
		N     int32  `json:"n"`
		RU    int64  `json:"ru"`
		RN    int32  `json:"rn"`
	}
	var filas []fila
	for i, c := range casos {
		r := resp[i]
		fmt.Fprintf(h, "%s,%s,%d,%d,%d,%d,%s,%s\n", c.De, c.A, c.Imp.Units, c.Imp.Nanos, r.Units, r.Nanos, r.Code, r.Err)
		if r.Err != "" {
			errores++
		}
		pu, pn := divisas.Convertir(c.Imp.Units, c.Imp.Nanos, c.De, c.A)
		if r.Err == "" && r.Units == pu && r.Nanos == pn && r.Code == c.A {
			iguales++
		} else if len(distintos) < 50 {
			distintos = append(distintos, map[string]interface{}{
				"de": c.De, "a": c.A, "units": c.Imp.Units, "nanos": c.Imp.Nanos,
				"servicio": r, "puerto": []int64{pu, int64(pn)}})
		}
		if c.Imp.Fijo && r.Err == "" {
			filas = append(filas, fila{c.De, c.A, c.Imp.Units, c.Imp.Nanos, r.Units, r.Nanos})
		}
	}
	out := map[string]interface{}{
		"servicio":              *addr,
		"semilla":               *semilla,
		"importes_fijos":        len(fijos),
		"importes_aleatorios":   *n,
		"codigos":               len(codigos),
		"casos":                 len(casos),
		"iguales":               iguales,
		"distintos":             len(casos) - iguales,
		"errores_servicio":      errores,
		"ejemplos_distintos":    distintos,
		"gsc_igual":             gscIgual,
		"gsc_servicio":          codigosServicio,
		"respuestas_sha256":     hex.EncodeToString(h.Sum(nil)),
		"segundos":              time.Since(t0).Seconds(),
		"muestra_filas":         len(filas),
	}
	texto, _ := json.MarshalIndent(out, "", " ")
	if *resumen != "" {
		os.WriteFile(*resumen, append(texto, '\n'), 0o644)
	} else {
		fmt.Println(string(texto))
	}
	if *muestra != "" {
		f, err := os.Create(*muestra)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		gz, _ := gzip.NewWriterLevel(f, gzip.BestCompression)
		gz.Header.ModTime = time.Unix(0, 0)
		json.NewEncoder(gz).Encode(map[string]interface{}{"respuestas_sha256": out["respuestas_sha256"], "gsc": codigosServicio, "filas": filas})
		gz.Close()
		f.Close()
	}
	if iguales != len(casos) || !gscIgual {
		os.Exit(1)
	}
}
