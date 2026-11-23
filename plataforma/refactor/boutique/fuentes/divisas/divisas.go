// Package divisas is the in-process currency conversion of the thesis treatment B3
// (rule R1, library variant): the conversion of Online Boutique's currencyservice
// (src/currencyservice/server.js, functions _carry, getSupportedCurrencies and
// convert, v0.10.7) ported to Go with the same rate table and the same IEEE-754
// double arithmetic that Node uses, so that every result is identical bit for bit.
//
// The rate table is the upstream file src/currencyservice/data/currency_conversion.json,
// copied next to this file at build time (construir.sh) and embedded, so the table
// cannot drift from the one the service reads.
//
// Arithmetic, step by step as in server.js:
//
//	units, nanos      int64 arrives as a decimal string (proto-loader longs: String)
//	                  and is coerced with ToNumber: float64(units) gives the same double.
//	rate              the JSON value is a string; ToNumber equals strconv.ParseFloat(s, 64).
//	a % 1, a % 1e9    JS % on doubles is C fmod, the same as math.Mod.
//	Math.floor        math.Floor.
//	Math.round        nearest integer, ties toward +Inf (not floor(x+0.5), which differs
//	                  for 0.49999999999999994): see redondearJS.
//	result.units      serialized by protobufjs through Long.fromValue(number): NaN -> 0,
//	                  saturation at +-2^63, truncation toward zero (see aInt64JS).
//	result.nanos      serialized through `value | 0` (ToInt32: NaN and Inf -> 0, wrap
//	                  modulo 2^32, see aInt32JS).
//	unknown code      data[code] is undefined and the arithmetic yields NaN, which the
//	                  serialization turns into 0: the service answers 0 units, 0 nanos
//	                  with currency_code = to_code. The port does the same.
package divisas

import (
	"bytes"
	_ "embed"
	"encoding/json"
	"math"
	"sort"
	"strconv"
)

//go:embed currency_conversion.json
var tablaJSON []byte

var (
	tasas   map[string]float64
	codigos []string // in the order of the JSON file, as Object.keys returns them
)

func init() {
	var crudo map[string]string
	if err := json.Unmarshal(tablaJSON, &crudo); err != nil {
		panic("divisas: currency_conversion.json: " + err.Error())
	}
	tasas = make(map[string]float64, len(crudo))
	for c, v := range crudo {
		f, err := strconv.ParseFloat(v, 64)
		if err != nil {
			panic("divisas: rate of " + c + ": " + err.Error())
		}
		tasas[c] = f
	}
	codigos = ordenDelArchivo(tablaJSON, crudo)
}

// ordenDelArchivo returns the keys in the order they appear in the JSON text. Object.keys
// keeps insertion order for non-integer keys, and json.Unmarshal into a map loses it.
func ordenDelArchivo(texto []byte, crudo map[string]string) []string {
	dec := json.NewDecoder(bytes.NewReader(texto))
	var out []string
	if _, err := dec.Token(); err != nil { // {
		return claves(crudo)
	}
	for dec.More() {
		t, err := dec.Token()
		if err != nil {
			return claves(crudo)
		}
		out = append(out, t.(string))
		if _, err := dec.Token(); err != nil { // value
			return claves(crudo)
		}
	}
	return out
}

func claves(m map[string]string) []string {
	out := make([]string, 0, len(m))
	for k := range m {
		out = append(out, k)
	}
	sort.Strings(out)
	return out
}

// Codigos is GetSupportedCurrencies: every code of the table, in the file order.
func Codigos() []string {
	out := make([]string, len(codigos))
	copy(out, codigos)
	return out
}

// tasa is data[code] coerced to a number: NaN when the code is not in the table.
func tasa(codigo string) float64 {
	if f, ok := tasas[codigo]; ok {
		return f
	}
	return math.NaN()
}

// acarrear is _carry(amount).
func acarrear(units, nanos float64) (float64, float64) {
	const fraccion = 1e9 // Math.pow(10, 9)
	nanos += math.Mod(units, 1) * fraccion
	units = math.Floor(units) + math.Floor(nanos/fraccion)
	nanos = math.Mod(nanos, fraccion)
	return units, nanos
}

// redondearJS is Math.round: the integer closest to x, ties toward +Inf.
func redondearJS(x float64) float64 {
	if math.IsNaN(x) || math.IsInf(x, 0) {
		return x
	}
	r := math.Floor(x)
	if x-r >= 0.5 { // x - floor(x) is exact for every finite double
		r++
	}
	return r
}

// aInt64JS is Long.fromValue(number) as protobufjs applies it to an int64 field.
func aInt64JS(x float64) int64 {
	const dos63 = 9223372036854775808.0
	switch {
	case math.IsNaN(x):
		return 0
	case x <= -dos63:
		return math.MinInt64
	case x+1 >= dos63:
		return math.MaxInt64
	case x < 0:
		return -aInt64JS(-x)
	}
	// fromBits((value % 2^32) | 0, (value / 2^32) | 0)
	bajo := uint32(aInt32JS(math.Mod(x, 4294967296.0)))
	alto := uint32(aInt32JS(x / 4294967296.0))
	return int64(uint64(alto)<<32 | uint64(bajo))
}

// aInt32JS is ToInt32(x), the conversion of `x | 0`.
func aInt32JS(x float64) int32 {
	if math.IsNaN(x) || math.IsInf(x, 0) {
		return 0
	}
	t := math.Trunc(x)
	m := math.Mod(t, 4294967296.0)
	if m < 0 {
		m += 4294967296.0
	}
	return int32(uint32(m))
}

// Convertir is convert(call): from (units, nanos, code) to the code `a`. It returns the
// units and nanos the service would put on the wire.
func Convertir(units int64, nanos int32, de, a string) (int64, int32) {
	td, ta := tasa(de), tasa(a)
	// Convert: from_currency --> EUR
	eu, en := acarrear(float64(units)/td, float64(nanos)/td)
	en = redondearJS(en)
	// Convert: EUR --> to_currency
	ru, rn := acarrear(eu*ta, en*ta)
	ru = math.Floor(ru)
	rn = math.Floor(rn)
	return aInt64JS(ru), aInt32JS(rn)
}
