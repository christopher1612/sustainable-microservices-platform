package main

import (
	"context"
	"testing"

	pb "github.com/GoogleCloudPlatform/microservices-demo/src/productcatalogservice/genproto"
	"google.golang.org/protobuf/proto"
)

// ListProductIds is the list of ids of ListProducts, in order, on the real catalogue;
// and its answer is what B5 stops transferring: the sizes are logged for the protocol.
func TestTesisListProductIdsEquivaleAListProducts(t *testing.T) {
	p := tesisCatalogoReal(t)
	lista, err := p.ListProducts(context.Background(), &pb.Empty{})
	if err != nil {
		t.Fatal(err)
	}
	ids, err := p.ListProductIds(context.Background(), &pb.Empty{})
	if err != nil {
		t.Fatal(err)
	}
	if len(ids.Ids) != len(lista.Products) {
		t.Fatalf("%d ids for %d products", len(ids.Ids), len(lista.Products))
	}
	for i, x := range lista.Products {
		if ids.Ids[i] != x.Id {
			t.Fatalf("id %d: %s, ListProducts has %s", i, ids.Ids[i], x.Id)
		}
	}
	t.Logf("ListProducts answer %d B, ListProductIds answer %d B (proto.Size)", proto.Size(lista), proto.Size(ids))
}
