package main

// tesis_tratamientos.go (thesis, campaigns B2 and B3): the treated paths of
// checkoutservice and its control point. With both flags off PlaceOrder makes the same
// calls, in the same order, as upstream v0.10.7.

import (
	"context"
	"fmt"
	"net/http"
	"os"

	"github.com/GoogleCloudPlatform/microservices-demo/src/checkoutservice/catalogo"
	"github.com/GoogleCloudPlatform/microservices-demo/src/checkoutservice/divisas"
	pb "github.com/GoogleCloudPlatform/microservices-demo/src/checkoutservice/genproto"
)

// productsBatch is prepOrderItems' catalogue read with flag lote: one GetProducts for
// the cart items, in order. No call for an empty cart (upstream makes none either). The
// error text is upstream's for the first item, since GetProducts fails as a whole.
func (cs *checkoutService) productsBatch(ctx context.Context, items []*pb.CartItem) ([]*pb.Product, error) {
	if len(items) == 0 {
		return []*pb.Product{}, nil
	}
	ids := make([]string, len(items))
	for i, it := range items {
		ids[i] = it.GetProductId()
	}
	if conCatalogoEnProceso() { // B6 with lote: in process
		ps, err := catalogo.Productos(ids)
		if err != nil {
			return nil, fmt.Errorf("failed to get product #%q", ids[0])
		}
		return ps, nil
	}
	resp, err := pb.NewProductCatalogServiceClient(cs.productCatalogSvcConn).
		GetProducts(ctx, &pb.GetProductsRequest{Ids: ids})
	if err != nil {
		return nil, fmt.Errorf("failed to get product #%q", ids[0])
	}
	if len(resp.GetProducts()) != len(ids) {
		return nil, fmt.Errorf("GetProducts returned %d products for %d ids", len(resp.GetProducts()), len(ids))
	}
	return resp.GetProducts(), nil
}

// convertirEnProceso is Convert run in process (flag divisas_en_proceso).
func convertirEnProceso(m *pb.Money, a string) *pb.Money {
	u, n := divisas.Convertir(m.GetUnits(), m.GetNanos(), m.GetCurrencyCode(), a)
	return &pb.Money{CurrencyCode: a, Units: u, Nanos: n}
}

// tesisServirAdmin serves GET /admin/estado and POST /admin/brazo on TESIS_ADMIN_PORT
// (8081 by default); checkoutservice has no HTTP server of its own.
func tesisServirAdmin() {
	puerto := os.Getenv("TESIS_ADMIN_PORT")
	if puerto == "" {
		puerto = "8081"
	}
	if err := http.ListenAndServe(":"+puerto, tesisMuxAdmin()); err != nil {
		log.Warnf("thesis control point on :%s: %v", puerto, err)
	}
}

// productoEnProceso is GetProduct answered by package catalogo (flag catalogo_en_proceso).
func productoEnProceso(id string) (*pb.Product, error) { return catalogo.Producto(id) }
