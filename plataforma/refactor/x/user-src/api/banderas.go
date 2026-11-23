package api

// banderas.go holds the treatment flags of the flagged user image (thesis, campaigns
// E1, S2 and S3) and their control point.
//
//   lectura_descartada  true (default): GET /customers/{id} and GET /login load the
//                       customer's addresses and cards and do not serialize them, as
//                       upstream 0.4.7 does. false: that discarded read is skipped.
//   proyeccion          true: GET /customers/{id}, /addresses/{id} and /cards/{id} with
//                       ?campos=a,b,c answer only those fields and the HAL self link.
//                       false (default): campos is ignored, as upstream.
//   relleno_kib         0 (default), 4, 16 or 64: a deterministic string of that many
//                       KiB in the field "relleno" of the customer document sent to
//                       orders (GET /customers/{id} asked with Accept application/hal+json,
//                       and the aggregated read). orders does not use the field.
//
//   GET  /admin/estado  -> {"lectura_descartada":true,"proyeccion":false,"relleno_kib":0}
//   POST /admin/brazo   {"relleno_kib":16} -> the state in force after the change
//
// Flags are read once per request with atomic loads; a change applies to the next
// request without restarting the process. An unknown flag or a bad value is rejected
// with 400 and changes nothing.

import (
	"encoding/json"
	"fmt"
	"net/http"
	"sync"
	"sync/atomic"
)

// Dosis admitted for relleno_kib.
var dosisRelleno = map[int]bool{0: true, 4: true, 16: true, 64: true}

var (
	banderasMu        sync.Mutex
	lecturaDescartada int32 = 1
	proyeccionActiva  int32
	rellenoKiB        int32
	rellenos          = construirRellenos()
)

type estadoBanderas struct {
	LecturaDescartada bool `json:"lectura_descartada"`
	Proyeccion        bool `json:"proyeccion"`
	RellenoKiB        int  `json:"relleno_kib"`
}

func leerBanderas() estadoBanderas {
	return estadoBanderas{
		LecturaDescartada: atomic.LoadInt32(&lecturaDescartada) == 1,
		Proyeccion:        atomic.LoadInt32(&proyeccionActiva) == 1,
		RellenoKiB:        int(atomic.LoadInt32(&rellenoKiB)),
	}
}

func conLecturaDescartada() bool { return atomic.LoadInt32(&lecturaDescartada) == 1 }
func conProyeccion() bool        { return atomic.LoadInt32(&proyeccionActiva) == 1 }

// rellenoActual is the padding string in force ("" with relleno_kib 0).
func rellenoActual() string { return rellenos[int(atomic.LoadInt32(&rellenoKiB))] }

// construirRellenos precomputes the padding of every dose: KiB*1024 bytes cycling over
// a-z, plain ASCII that encoding/json copies without escapes.
func construirRellenos() map[int]string {
	out := map[int]string{}
	for kib := range dosisRelleno {
		b := make([]byte, kib*1024)
		for i := range b {
			b[i] = byte('a' + i%26)
		}
		out[kib] = string(b)
	}
	return out
}

func booleano(v bool) int32 {
	if v {
		return 1
	}
	return 0
}

// aplicarBanderas validates every change first and then applies all of them.
func aplicarBanderas(cambios map[string]interface{}) (estadoBanderas, error) {
	banderasMu.Lock()
	defer banderasMu.Unlock()
	nuevo := leerBanderas()
	for clave, valor := range cambios {
		switch clave {
		case "lectura_descartada", "proyeccion":
			b, ok := valor.(bool)
			if !ok {
				return leerBanderas(), fmt.Errorf("flag %s must be true or false", clave)
			}
			if clave == "lectura_descartada" {
				nuevo.LecturaDescartada = b
			} else {
				nuevo.Proyeccion = b
			}
		case "relleno_kib":
			f, ok := valor.(float64)
			if !ok || f != float64(int(f)) || !dosisRelleno[int(f)] {
				return leerBanderas(), fmt.Errorf("relleno_kib must be 0, 4, 16 or 64")
			}
			nuevo.RellenoKiB = int(f)
		default:
			return leerBanderas(), fmt.Errorf("unknown flag: %s", clave)
		}
	}
	atomic.StoreInt32(&lecturaDescartada, booleano(nuevo.LecturaDescartada))
	atomic.StoreInt32(&proyeccionActiva, booleano(nuevo.Proyeccion))
	atomic.StoreInt32(&rellenoKiB, int32(nuevo.RellenoKiB))
	return leerBanderas(), nil
}

func escribirJSON(w http.ResponseWriter, code int, v interface{}) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	json.NewEncoder(w).Encode(v)
}

func manejarEstado(w http.ResponseWriter, r *http.Request) {
	escribirJSON(w, http.StatusOK, leerBanderas())
}

func manejarBrazo(w http.ResponseWriter, r *http.Request) {
	defer r.Body.Close()
	cambios := map[string]interface{}{}
	if err := json.NewDecoder(r.Body).Decode(&cambios); err != nil {
		escribirJSON(w, http.StatusBadRequest, map[string]interface{}{"error": err.Error(), "estado": leerBanderas()})
		return
	}
	estado, err := aplicarBanderas(cambios)
	if err != nil {
		escribirJSON(w, http.StatusBadRequest, map[string]interface{}{"error": err.Error(), "estado": estado})
		return
	}
	escribirJSON(w, http.StatusOK, estado)
}
