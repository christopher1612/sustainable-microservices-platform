package main

// tesis_banderas.go (thesis, campaigns B2 to B6): the treatment flags of the flagged
// frontend and checkoutservice images and their control point, with the same interface
// as the flagged Sock Shop images (plataforma/refactor/x/):
//
//	lote                false (default): one GetProduct per product, as upstream.
//	                    true: the products a handler needs go in one GetProducts call
//	                    (B2, rule R2 batch).
//	divisas_en_proceso  false (default): GetSupportedCurrencies and Convert are RPCs to
//	                    currencyservice, as upstream. true: both run in process with the
//	                    port of package divisas (B3, rule R1 library variant).
//	catalogo_en_proceso false (default): the catalogue reads are RPCs to
//	                    productcatalogservice, as upstream. true: they are answered in
//	                    process by package catalogo (B6, rule R1 library variant on the
//	                    catalogue).
//
//	GET  /admin/estado  -> {"lote":false,"divisas_en_proceso":false,"divisas_fijas":false,
//	                        "catalogo_en_proceso":false,"catalogo_fijo":false, ...extras}
//	POST /admin/brazo   {"lote":true} -> the state in force after the change
//	GET  /admin/llamadas -> {"total": N, "por_servicio": {"productcatalogservice": n, ...},
//	                        "por_metodo": {"hipstershop.ProductCatalogService/GetProduct": n, ...}}
//	                       client RPCs ended since the process started (tesis_observacion.go)
//
// Start values come from the environment: TESIS_LOTE=1, TESIS_DIVISAS_EN_PROCESO=1 and
// TESIS_CATALOGO_EN_PROCESO=1. TESIS_DIVISAS_FIJAS=1 (the treated arm of B3, where
// currencyservice is not deployed) rejects any change of divisas_en_proceso, so the arm
// cannot be switched back to a service that does not exist; TESIS_CATALOGO_FIJO=1 does
// the same with catalogo_en_proceso (an arm without productcatalogservice).
//
// Flags are read with atomic loads once per use; a change applies to the next request
// without restarting the process. An unknown flag or a bad value is rejected with 400
// and changes nothing.
//
// A service can add flags of its own (the frontend cache of B4, tesis_cache.go) by
// appending a tesisExtra in an init function: its keys are validated with the others,
// applied after them, and its state is merged into GET /admin/estado. Services that
// register none (checkoutservice) reject those keys as unknown.

import (
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"strings"
	"sync"
	"sync/atomic"
)

var (
	tesisBanderasMu  sync.Mutex
	tesisLote        atomic.Bool
	tesisDivisas     atomic.Bool
	tesisDivisasFija = os.Getenv("TESIS_DIVISAS_FIJAS") == "1"
	tesisCatEnProceso atomic.Bool
	tesisCatalogoFijo = os.Getenv("TESIS_CATALOGO_FIJO") == "1"
)

func init() {
	tesisLote.Store(os.Getenv("TESIS_LOTE") == "1")
	tesisDivisas.Store(os.Getenv("TESIS_DIVISAS_EN_PROCESO") == "1")
	tesisCatEnProceso.Store(os.Getenv("TESIS_CATALOGO_EN_PROCESO") == "1")
}

type tesisEstado struct {
	Lote              bool `json:"lote"`
	DivisasEnProceso  bool `json:"divisas_en_proceso"`
	DivisasFijas      bool `json:"divisas_fijas"`
	CatalogoEnProceso bool `json:"catalogo_en_proceso"`
	CatalogoFijo      bool `json:"catalogo_fijo"`
}

// tesisExtra is a group of service-specific flags.
type tesisExtra struct {
	claves  map[string]bool
	validar func(clave string, valor interface{}) error // the value is acceptable
	aplicar func(cambios map[string]interface{})         // only the keys of this group
	estado  func() map[string]interface{}                // merged into /admin/estado
}

var tesisExtras []tesisExtra

func conLote() bool             { return tesisLote.Load() }
func conDivisasEnProceso() bool { return tesisDivisas.Load() }
func conCatalogoEnProceso() bool { return tesisCatEnProceso.Load() }

func tesisLeer() tesisEstado {
	return tesisEstado{Lote: tesisLote.Load(), DivisasEnProceso: tesisDivisas.Load(), DivisasFijas: tesisDivisasFija,
		CatalogoEnProceso: tesisCatEnProceso.Load(), CatalogoFijo: tesisCatalogoFijo}
}

// tesisAplicar validates every change first and then applies all of them.
func tesisAplicar(cambios map[string]interface{}) (tesisEstado, error) {
	tesisBanderasMu.Lock()
	defer tesisBanderasMu.Unlock()
	nuevo := tesisLeer()
	extras := make([]map[string]interface{}, len(tesisExtras))
	for clave, valor := range cambios {
		b, ok := valor.(bool)
		switch clave {
		case "lote":
			if !ok {
				return tesisLeer(), fmt.Errorf("flag lote must be true or false")
			}
			nuevo.Lote = b
		case "divisas_en_proceso":
			if !ok {
				return tesisLeer(), fmt.Errorf("flag divisas_en_proceso must be true or false")
			}
			if tesisDivisasFija && b != nuevo.DivisasEnProceso {
				return tesisLeer(), fmt.Errorf("divisas_en_proceso is fixed in this arm (TESIS_DIVISAS_FIJAS=1)")
			}
			nuevo.DivisasEnProceso = b
		case "catalogo_en_proceso":
			if !ok {
				return tesisLeer(), fmt.Errorf("flag catalogo_en_proceso must be true or false")
			}
			if tesisCatalogoFijo && b != nuevo.CatalogoEnProceso {
				return tesisLeer(), fmt.Errorf("catalogo_en_proceso is fixed in this arm (TESIS_CATALOGO_FIJO=1)")
			}
			nuevo.CatalogoEnProceso = b
		default:
			grupo := -1
			for i, e := range tesisExtras {
				if e.claves[clave] {
					grupo = i
					break
				}
			}
			if grupo < 0 {
				return tesisLeer(), fmt.Errorf("unknown flag: %s", clave)
			}
			if err := tesisExtras[grupo].validar(clave, valor); err != nil {
				return tesisLeer(), err
			}
			if extras[grupo] == nil {
				extras[grupo] = map[string]interface{}{}
			}
			extras[grupo][clave] = valor
		}
	}
	tesisLote.Store(nuevo.Lote)
	tesisDivisas.Store(nuevo.DivisasEnProceso)
	tesisCatEnProceso.Store(nuevo.CatalogoEnProceso)
	for i, c := range extras {
		if c != nil {
			tesisExtras[i].aplicar(c)
		}
	}
	return tesisLeer(), nil
}

// tesisEstadoJSON is the state of every flag: the common ones and those of the extras.
func tesisEstadoJSON(e tesisEstado) map[string]interface{} {
	out := map[string]interface{}{"lote": e.Lote, "divisas_en_proceso": e.DivisasEnProceso, "divisas_fijas": e.DivisasFijas,
		"catalogo_en_proceso": e.CatalogoEnProceso, "catalogo_fijo": e.CatalogoFijo}
	for _, x := range tesisExtras {
		for k, v := range x.estado() {
			out[k] = v
		}
	}
	return out
}

func tesisJSON(w http.ResponseWriter, code int, v interface{}) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	json.NewEncoder(w).Encode(v)
}

func tesisManejarEstado(w http.ResponseWriter, r *http.Request) {
	tesisJSON(w, http.StatusOK, tesisEstadoJSON(tesisLeer()))
}

func tesisManejarBrazo(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		tesisJSON(w, http.StatusMethodNotAllowed, map[string]interface{}{"error": "POST only", "estado": tesisEstadoJSON(tesisLeer())})
		return
	}
	defer r.Body.Close()
	cambios := map[string]interface{}{}
	if err := json.NewDecoder(r.Body).Decode(&cambios); err != nil {
		tesisJSON(w, http.StatusBadRequest, map[string]interface{}{"error": err.Error(), "estado": tesisEstadoJSON(tesisLeer())})
		return
	}
	estado, err := tesisAplicar(cambios)
	if err != nil {
		tesisJSON(w, http.StatusBadRequest, map[string]interface{}{"error": err.Error(), "estado": tesisEstadoJSON(estado)})
		return
	}
	tesisJSON(w, http.StatusOK, tesisEstadoJSON(estado))
}

// tesisManejarLlamadas returns the client RPC counters. por_servicio uses the deployment
// name (hipstershop.ProductCatalogService -> productcatalogservice).
func tesisManejarLlamadas(w http.ResponseWriter, r *http.Request) {
	metodos := tesisContadores()
	servicios := map[string]int64{}
	var total int64
	for m, n := range metodos {
		total += n
		servicios[tesisServicioDe(m)] += n
	}
	tesisJSON(w, http.StatusOK, map[string]interface{}{"total": total, "por_servicio": servicios, "por_metodo": metodos})
}

func tesisServicioDe(metodo string) string {
	s := strings.TrimPrefix(metodo, "/")
	if i := strings.Index(s, "/"); i >= 0 {
		s = s[:i]
	}
	if i := strings.LastIndex(s, "."); i >= 0 {
		s = s[i+1:]
	}
	return strings.ToLower(s)
}

// tesisMuxAdmin serves the control point alone (checkoutservice, on TESIS_ADMIN_PORT).
func tesisMuxAdmin() *http.ServeMux {
	m := http.NewServeMux()
	m.HandleFunc("/admin/estado", tesisManejarEstado)
	m.HandleFunc("/admin/brazo", tesisManejarBrazo)
	m.HandleFunc("/admin/llamadas", tesisManejarLlamadas)
	return m
}
