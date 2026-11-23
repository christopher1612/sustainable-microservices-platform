package main

// tesis_lote.go (thesis, campaign B2, rule R2 batch): ProductCatalogService.GetProducts.
// One pass over the catalogue per requested id, the same lookup GetProduct makes, so the
// provider composes the batch from its store without repeating any other work (the
// realization condition of R2). The extra latency of EXTRA_LATENCY, if set, is paid
// once per call, as in every other method.

import (
	"context"
	"time"

	pb "github.com/GoogleCloudPlatform/microservices-demo/src/productcatalogservice/genproto"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
)

func (p *productCatalog) GetProducts(ctx context.Context, req *pb.GetProductsRequest) (*pb.ListProductsResponse, error) {
	time.Sleep(extraLatency)

	catalog := p.parseCatalog()
	out := make([]*pb.Product, 0, len(req.GetIds()))
	for _, id := range req.GetIds() {
		var found *pb.Product
		for _, product := range catalog {
			if id == product.Id {
				found = product
				break
			}
		}
		if found == nil {
			return nil, status.Errorf(codes.NotFound, "no product with ID %s", id)
		}
		out = append(out, found)
	}
	return &pb.ListProductsResponse{Products: out}, nil
}
