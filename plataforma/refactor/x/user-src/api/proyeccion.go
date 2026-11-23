package api

// proyeccion.go: native R4 projection and R4 padding of the flagged user image.
//
// The projection writes the requested fields straight into a buffer, in the order
// requested, followed by the HAL self link (the resource identity that the orders HAL
// reader turns into the id). No map and no re-encoding of the full document: the full
// struct is never serialized when campos applies. Unknown or repeated fields are
// skipped. The output ends with a newline, like json.Encoder.

import (
	"bytes"
	"encoding/json"
	"strings"

	"github.com/microservices-demo/user/users"
)

// cuerpoCrudo is a response already encoded; encodeResponse writes it as is.
type cuerpoCrudo []byte

// usuarioConRelleno is the customer document with the R4 padding field at the end.
// Embedding keeps the upstream field set and order (the two "-," fields still cancel out).
type usuarioConRelleno struct {
	users.User
	Relleno string `json:"relleno"`
}

// parseCampos splits ?campos=a,b,c; nil when empty.
func parseCampos(raw string) []string {
	var out []string
	for _, c := range strings.Split(raw, ",") {
		if c = strings.TrimSpace(c); c != "" {
			out = append(out, c)
		}
	}
	return out
}

func proyectar(campos []string, valores map[string]string, links users.Links) cuerpoCrudo {
	var buf bytes.Buffer
	buf.WriteByte('{')
	vistos := map[string]bool{}
	primero := true
	escribir := func(clave string, valor []byte) {
		if !primero {
			buf.WriteByte(',')
		}
		primero = false
		k, _ := json.Marshal(clave)
		buf.Write(k)
		buf.WriteByte(':')
		buf.Write(valor)
	}
	for _, c := range campos {
		v, ok := valores[c]
		if !ok || vistos[c] {
			continue
		}
		vistos[c] = true
		s, _ := json.Marshal(v)
		escribir(c, s)
	}
	if self, ok := links["self"]; ok {
		href, _ := json.Marshal(self.Valor())
		escribir("_links", []byte(`{"self":{"href":`+string(href)+`}}`))
	}
	buf.WriteString("}\n")
	return cuerpoCrudo(buf.Bytes())
}

func proyectarUsuario(u users.User, campos []string) cuerpoCrudo {
	return proyectar(campos, map[string]string{
		"firstName": u.FirstName, "lastName": u.LastName, "username": u.Username, "id": u.UserID,
	}, u.Links)
}

func proyectarDireccion(a users.Address, campos []string) cuerpoCrudo {
	return proyectar(campos, map[string]string{
		"street": a.Street, "number": a.Number, "country": a.Country, "city": a.City, "postcode": a.PostCode, "id": a.ID,
	}, a.Links)
}

func proyectarTarjeta(c users.Card, campos []string) cuerpoCrudo {
	return proyectar(campos, map[string]string{
		"longNum": c.LongNum, "expires": c.Expires, "ccv": c.CCV, "id": c.ID,
	}, c.Links)
}
