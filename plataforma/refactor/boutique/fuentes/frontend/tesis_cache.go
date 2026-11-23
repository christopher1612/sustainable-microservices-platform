package main

// tesis_cache.go (thesis, campaign B4, rule R5): an in-process cache of the frontend's
// repeated reads of stable data, the caching tactic of Xiao, Gao and Bogner (2025, P3)
// switched by flags in one copy instead of a separate build.
//
//	cache_catalogo  false (default): ListProducts and GetProduct go to
//	                productcatalogservice on every use, as upstream. true: their answers
//	                are kept in process for cache_ttl_s seconds (with flag lote, the ids
//	                of a GetProducts are looked up one by one and only the missing ones
//	                are asked for, in one GetProducts).
//	cache_divisas   false (default). true: the answer of GetSupportedCurrencies is kept
//	                the same way (it is the code list of the rate table in the image of
//	                currencyservice; with divisas_en_proceso there is no call to keep).
//	                Convert is never cached.
//	cache_ttl_s     time to live of an entry, in seconds (> 0; 300 by default, the five
//	                minutes of Xiao et al.).
//	cache_max       entries kept at most (>= 1; 64 by default, the catalogue has nine
//	                products); a new key beyond it evicts the oldest entry.
//
// Start values: TESIS_CACHE_CATALOGO=1, TESIS_CACHE_DIVISAS=1, TESIS_CACHE_TTL_S,
// TESIS_CACHE_MAX. Any POST /admin/brazo that names a cache key empties the cache, so
// every window of a campaign starts cold whatever the arm before it (the ramp warms it).
// Only successful answers are kept. Two requests that miss the same key at once both
// call the provider (no request coalescing, as in P3); both count as misses.
//
// Counters, cumulative since the process started (they survive the emptying, so that a
// campaign can difference them around a window), in GET /admin/estado:
//
//	"cache": {"entradas": n, "aciertos": n, "fallos": n, "expirados": n, "desalojos": n,
//	          "por_clase": {"ListProducts": {"aciertos": n, "fallos": n}, "GetProduct": {...},
//	                        "GetSupportedCurrencies": {...}}}
//
// fallos counts every miss; expirados, the misses that found an expired entry.
//
// The cached values are the protobuf messages and slices the client returned; the
// frontend only reads them (handlers copy what they render), so sharing them between
// requests is safe. The equivalence with the cache on and off is checked by
// tesis_cache_test.go on the declared journey (pages byte for byte).

import (
	"context"
	"fmt"
	"os"
	"strconv"
	"sync"
	"sync/atomic"
	"time"

	pb "github.com/GoogleCloudPlatform/microservices-demo/src/frontend/genproto"
)

const (
	tesisClaseLista   = "ListProducts"
	tesisClaseProd    = "GetProduct"
	tesisClaseDivisas = "GetSupportedCurrencies"
)

type tesisEntrada struct {
	valor interface{}
	t     time.Time
}

type tesisContadoresClase struct {
	aciertos, fallos atomic.Int64
}

type tesisCacheT struct {
	mu        sync.Mutex
	m         map[string]tesisEntrada
	ttl       time.Duration
	max       int
	expirados atomic.Int64
	desalojos atomic.Int64
	clases    map[string]*tesisContadoresClase
}

var (
	tesisCacheCatalogo atomic.Bool
	tesisCacheDivisas  atomic.Bool
	tesisReloj         = time.Now // replaced in the tests
	tesisCache         = &tesisCacheT{
		m: map[string]tesisEntrada{}, ttl: 300 * time.Second, max: 64,
		clases: map[string]*tesisContadoresClase{tesisClaseLista: {}, tesisClaseProd: {}, tesisClaseDivisas: {}},
	}
)

func conCacheCatalogo() bool { return tesisCacheCatalogo.Load() }
func conCacheDivisas() bool  { return tesisCacheDivisas.Load() }

func init() {
	tesisCacheCatalogo.Store(os.Getenv("TESIS_CACHE_CATALOGO") == "1")
	tesisCacheDivisas.Store(os.Getenv("TESIS_CACHE_DIVISAS") == "1")
	if v, err := strconv.ParseFloat(os.Getenv("TESIS_CACHE_TTL_S"), 64); err == nil && v > 0 {
		tesisCache.ttl = time.Duration(v * float64(time.Second))
	}
	if v, err := strconv.Atoi(os.Getenv("TESIS_CACHE_MAX")); err == nil && v >= 1 {
		tesisCache.max = v
	}
	tesisExtras = append(tesisExtras, tesisExtra{
		claves:  map[string]bool{"cache_catalogo": true, "cache_divisas": true, "cache_ttl_s": true, "cache_max": true},
		validar: tesisCacheValidar,
		aplicar: tesisCacheAplicar,
		estado:  tesisCacheEstado,
	})
}

func tesisCacheValidar(clave string, valor interface{}) error {
	switch clave {
	case "cache_catalogo", "cache_divisas":
		if _, ok := valor.(bool); !ok {
			return fmt.Errorf("flag %s must be true or false", clave)
		}
	case "cache_ttl_s":
		if f, ok := valor.(float64); !ok || f <= 0 {
			return fmt.Errorf("cache_ttl_s must be a number of seconds > 0")
		}
	case "cache_max":
		if f, ok := valor.(float64); !ok || f < 1 || f != float64(int(f)) {
			return fmt.Errorf("cache_max must be an integer >= 1")
		}
	}
	return nil
}

func tesisCacheAplicar(c map[string]interface{}) {
	tesisCache.mu.Lock()
	defer tesisCache.mu.Unlock()
	if v, ok := c["cache_catalogo"]; ok {
		tesisCacheCatalogo.Store(v.(bool))
	}
	if v, ok := c["cache_divisas"]; ok {
		tesisCacheDivisas.Store(v.(bool))
	}
	if v, ok := c["cache_ttl_s"]; ok {
		tesisCache.ttl = time.Duration(v.(float64) * float64(time.Second))
	}
	if v, ok := c["cache_max"]; ok {
		tesisCache.max = int(v.(float64))
	}
	tesisCache.m = map[string]tesisEntrada{}
}

func tesisCacheEstado() map[string]interface{} {
	tesisCache.mu.Lock()
	entradas, ttl, max := len(tesisCache.m), tesisCache.ttl, tesisCache.max
	tesisCache.mu.Unlock()
	var aciertos, fallos int64
	clases := map[string]interface{}{}
	for nombre, c := range tesisCache.clases {
		a, f := c.aciertos.Load(), c.fallos.Load()
		aciertos += a
		fallos += f
		clases[nombre] = map[string]int64{"aciertos": a, "fallos": f}
	}
	return map[string]interface{}{
		"cache_catalogo": conCacheCatalogo(), "cache_divisas": conCacheDivisas(),
		"cache_ttl_s": ttl.Seconds(), "cache_max": max,
		"cache": map[string]interface{}{"entradas": entradas, "aciertos": aciertos, "fallos": fallos,
			"expirados": tesisCache.expirados.Load(), "desalojos": tesisCache.desalojos.Load(), "por_clase": clases},
	}
}

// leer returns the live entry of key and counts the hit or the miss in its class.
func (c *tesisCacheT) leer(clase, clave string) (interface{}, bool) {
	c.mu.Lock()
	e, ok := c.m[clave]
	vivo := ok && tesisReloj().Sub(e.t) < c.ttl
	if ok && !vivo {
		delete(c.m, clave)
		c.expirados.Add(1)
	}
	c.mu.Unlock()
	if vivo {
		c.clases[clase].aciertos.Add(1)
		return e.valor, true
	}
	c.clases[clase].fallos.Add(1)
	return nil, false
}

// guardar keeps valor under key; a new key beyond cache_max evicts the oldest entry.
func (c *tesisCacheT) guardar(clave string, valor interface{}) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if _, ok := c.m[clave]; !ok && len(c.m) >= c.max {
		var viejo string
		var t time.Time
		for k, e := range c.m {
			if viejo == "" || e.t.Before(t) {
				viejo, t = k, e.t
			}
		}
		delete(c.m, viejo)
		c.desalojos.Add(1)
	}
	c.m[clave] = tesisEntrada{valor: valor, t: tesisReloj()}
}

// listProductsCached is getProducts with cache_catalogo.
func (fe *frontendServer) listProductsCached(ctx context.Context) ([]*pb.Product, error) {
	if v, ok := tesisCache.leer(tesisClaseLista, tesisClaseLista); ok {
		return v.([]*pb.Product), nil
	}
	resp, err := pb.NewProductCatalogServiceClient(fe.productCatalogSvcConn).ListProducts(ctx, &pb.Empty{})
	if err != nil {
		return resp.GetProducts(), err
	}
	tesisCache.guardar(tesisClaseLista, resp.GetProducts())
	return resp.GetProducts(), nil
}

// getProductCached is getProduct with cache_catalogo.
func (fe *frontendServer) getProductCached(ctx context.Context, id string) (*pb.Product, error) {
	clave := tesisClaseProd + "/" + id
	if v, ok := tesisCache.leer(tesisClaseProd, clave); ok {
		return v.(*pb.Product), nil
	}
	resp, err := pb.NewProductCatalogServiceClient(fe.productCatalogSvcConn).GetProduct(ctx, &pb.GetProductRequest{Id: id})
	if err != nil {
		return resp, err
	}
	tesisCache.guardar(clave, resp)
	return resp, nil
}

// getProductsByIDCached is getProductsByID (flag lote) with cache_catalogo: the ids are
// looked up one by one (each lookup is a hit or a miss of class GetProduct) and the
// missing ones, in order and without repetition, go in one GetProducts.
func (fe *frontendServer) getProductsByIDCached(ctx context.Context, ids []string) ([]*pb.Product, error) {
	out := make([]*pb.Product, len(ids))
	var faltan []string
	pedido := map[string]bool{}
	for i, id := range ids {
		if v, ok := tesisCache.leer(tesisClaseProd, tesisClaseProd+"/"+id); ok {
			out[i] = v.(*pb.Product)
		} else if !pedido[id] {
			pedido[id] = true
			faltan = append(faltan, id)
		}
	}
	if len(faltan) == 0 {
		return out, nil
	}
	resp, err := pb.NewProductCatalogServiceClient(fe.productCatalogSvcConn).
		GetProducts(ctx, &pb.GetProductsRequest{Ids: faltan})
	if err != nil {
		return nil, err
	}
	if len(resp.GetProducts()) != len(faltan) {
		return nil, fmt.Errorf("GetProducts returned %d products for %d ids", len(resp.GetProducts()), len(faltan))
	}
	nuevos := map[string]*pb.Product{}
	for i, id := range faltan {
		nuevos[id] = resp.GetProducts()[i]
		tesisCache.guardar(tesisClaseProd+"/"+id, nuevos[id])
	}
	for i, id := range ids {
		if out[i] == nil {
			out[i] = nuevos[id]
		}
	}
	return out, nil
}

// supportedCurrenciesCached is the GetSupportedCurrencies call with cache_divisas (the
// code list before the frontend's whitelist).
func (fe *frontendServer) supportedCurrenciesCached(ctx context.Context) ([]string, error) {
	if v, ok := tesisCache.leer(tesisClaseDivisas, tesisClaseDivisas); ok {
		return v.([]string), nil
	}
	currs, err := pb.NewCurrencyServiceClient(fe.currencySvcConn).GetSupportedCurrencies(ctx, &pb.Empty{})
	if err != nil {
		return nil, err
	}
	tesisCache.guardar(tesisClaseDivisas, currs.GetCurrencyCodes())
	return currs.GetCurrencyCodes(), nil
}
