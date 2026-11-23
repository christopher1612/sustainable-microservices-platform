// Package catalogo (thesis, campaign B6, rule R1 library variant on the catalogue): the
// product catalogue of productcatalogservice v0.10.7 read in process. products.json is
// the upstream file, copied next to this one at build time (construir.sh) and embedded;
// it is parsed once, with protojson, into the service's own ListProductsResponse, so the
// answers are those of loadCatalogFromLocalFile without the network hop. The import path
// MODULO is replaced at build time by the module of the service (frontend,
// checkoutservice). The answers are checked against the real service by catalogo_test.go
// (testdata/oraculo.json.gz, recorded from tesis-ob-productcatalogservice).
package catalogo

import (
	_ "embed"
	"sync"

	pb "MODULO/genproto"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/encoding/protojson"
)

//go:embed products.json
var productsJSON []byte

var (
	una     sync.Once
	lista   *pb.ListProductsResponse
	errInit error
)

func cargar() {
	lista = &pb.ListProductsResponse{}
	errInit = protojson.Unmarshal(productsJSON, lista)
}

// Lista is ListProducts: every product, in the order of products.json.
func Lista() ([]*pb.Product, error) {
	una.Do(cargar)
	if errInit != nil {
		return nil, errInit
	}
	return lista.GetProducts(), nil
}

// Producto is GetProduct: the product with that id, or NotFound with the upstream text.
func Producto(id string) (*pb.Product, error) {
	ps, err := Lista()
	if err != nil {
		return nil, err
	}
	for _, p := range ps {
		if p.GetId() == id {
			return p, nil
		}
	}
	return nil, status.Errorf(codes.NotFound, "no product with ID %s", id)
}

// Productos is GetProducts (B2): the products of ids, in order and with repetitions;
// NotFound if any id is unknown.
func Productos(ids []string) ([]*pb.Product, error) {
	out := make([]*pb.Product, 0, len(ids))
	for _, id := range ids {
		p, err := Producto(id)
		if err != nil {
			return nil, err
		}
		out = append(out, p)
	}
	return out, nil
}

// Ids is ListProductIds (B5): the ids of Lista, in order.
func Ids() ([]string, error) {
	ps, err := Lista()
	if err != nil {
		return nil, err
	}
	out := make([]string, len(ps))
	for i, p := range ps {
		out[i] = p.GetId()
	}
	return out, nil
}
