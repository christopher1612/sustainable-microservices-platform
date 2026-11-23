package main

import (
	"context"
	"math/rand"
	"testing"

	pb "github.com/GoogleCloudPlatform/microservices-demo/src/productcatalogservice/genproto"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/proto"
)

// The real catalogue (products.json of the tag), as the deployed service loads it.
func tesisCatalogoReal(t *testing.T) *productCatalog {
	p := &productCatalog{}
	if err := loadCatalog(&p.catalog); err != nil {
		t.Fatal(err)
	}
	if len(p.catalog.Products) != 9 {
		t.Fatalf("catalogue with %d products", len(p.catalog.Products))
	}
	return p
}

func tesisComparar(t *testing.T, p *productCatalog, ids []string) {
	t.Helper()
	lote, err := p.GetProducts(context.Background(), &pb.GetProductsRequest{Ids: ids})
	if err != nil {
		t.Fatalf("GetProducts(%v): %v", ids, err)
	}
	if len(lote.Products) != len(ids) {
		t.Fatalf("GetProducts(%v): %d products", ids, len(lote.Products))
	}
	for i, id := range ids {
		uno, err := p.GetProduct(context.Background(), &pb.GetProductRequest{Id: id})
		if err != nil {
			t.Fatal(err)
		}
		if !proto.Equal(uno, lote.Products[i]) {
			t.Fatalf("GetProducts(%v)[%d] differs from GetProduct(%s)", ids, i, id)
		}
	}
}

// Every sequence with repetition of length 0 to 3 over the 9 ids, and 2000 random
// sequences of length 4 to 12: GetProducts(ids)[i] equals GetProduct(ids[i]).
func TestTesisGetProductsEquivaleAGetProduct(t *testing.T) {
	p := tesisCatalogoReal(t)
	var todos []string
	for _, x := range p.catalog.Products {
		todos = append(todos, x.Id)
	}
	tesisComparar(t, p, nil)
	n := 1
	for _, a := range todos {
		tesisComparar(t, p, []string{a})
		for _, b := range todos {
			tesisComparar(t, p, []string{a, b})
			for _, c := range todos {
				tesisComparar(t, p, []string{a, b, c})
				n++
			}
		}
	}
	rng := rand.New(rand.NewSource(20261114))
	for i := 0; i < 2000; i++ {
		ids := make([]string, 4+rng.Intn(9))
		for j := range ids {
			ids[j] = todos[rng.Intn(len(todos))]
		}
		tesisComparar(t, p, ids)
	}
}

func TestTesisGetProductsNotFound(t *testing.T) {
	p := tesisCatalogoReal(t)
	_, err := p.GetProducts(context.Background(), &pb.GetProductsRequest{Ids: []string{"OLJCESPC7Z", "NOEXISTE"}})
	if status.Code(err) != codes.NotFound {
		t.Fatalf("got %v, want NotFound", err)
	}
	_, err1 := p.GetProduct(context.Background(), &pb.GetProductRequest{Id: "NOEXISTE"})
	if status.Convert(err).Message() != status.Convert(err1).Message() {
		t.Fatalf("message %q, GetProduct %q", status.Convert(err).Message(), status.Convert(err1).Message())
	}
}
