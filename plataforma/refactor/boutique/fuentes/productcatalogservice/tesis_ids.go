package main

// tesis_ids.go (thesis, campaign B5, rule R4): ProductCatalogService.ListProductIds.
// recommendationservice asks for the whole catalogue (ListProducts) and uses only the
// product ids; this method returns those ids, in the order of ListProducts, from the
// same parse of the catalogue. The extra latency of EXTRA_LATENCY, if set, is paid once
// per call, as in ListProducts.

import (
	"context"
	"time"

	pb "github.com/GoogleCloudPlatform/microservices-demo/src/productcatalogservice/genproto"
)

func (p *productCatalog) ListProductIds(context.Context, *pb.Empty) (*pb.ProductIds, error) {
	time.Sleep(extraLatency)

	catalog := p.parseCatalog()
	ids := make([]string, len(catalog))
	for i, product := range catalog {
		ids[i] = product.Id
	}
	return &pb.ProductIds{Ids: ids}, nil
}
