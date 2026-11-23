package main

// tesis_tratamientos.go (thesis, campaigns B2 and B3): the treated paths of the frontend
// (the cached paths of B4 are in tesis_cache.go).
// Each one is taken only when its flag is on (tesis_banderas.go); with both flags off
// the handlers make the same calls, in the same order, as upstream v0.10.7.

import (
	"context"

	"github.com/GoogleCloudPlatform/microservices-demo/src/frontend/catalogo"
	"github.com/GoogleCloudPlatform/microservices-demo/src/frontend/divisas"
	pb "github.com/GoogleCloudPlatform/microservices-demo/src/frontend/genproto"
	"github.com/pkg/errors"
)

// getProductsByID is ProductCatalogService.GetProducts: the products of ids, in order and
// with repetitions. No call for an empty list (upstream makes no GetProduct then either).
func (fe *frontendServer) getProductsByID(ctx context.Context, ids []string) ([]*pb.Product, error) {
	if len(ids) == 0 {
		return []*pb.Product{}, nil
	}
	if conCatalogoEnProceso() { // B6 with lote: in process
		return catalogo.Productos(ids)
	}
	if conCacheCatalogo() { // B4 with lote
		return fe.getProductsByIDCached(ctx, ids)
	}
	resp, err := pb.NewProductCatalogServiceClient(fe.productCatalogSvcConn).
		GetProducts(ctx, &pb.GetProductsRequest{Ids: ids})
	if err != nil {
		return nil, err
	}
	return resp.GetProducts(), nil
}

// recommendationIDs is the ListRecommendations half of getRecommendations.
func (fe *frontendServer) recommendationIDs(ctx context.Context, userID string, productIDs []string) ([]string, error) {
	resp, err := pb.NewRecommendationServiceClient(fe.recommendationSvcConn).ListRecommendations(ctx,
		&pb.ListRecommendationsRequest{UserId: userID, ProductIds: productIDs})
	if err != nil {
		return nil, err
	}
	return resp.GetProductIds(), nil
}

// recommendationsBatch is getRecommendations with flag lote: the same ListRecommendations
// and one GetProducts for every recommended id. As upstream, all of them are asked for
// and only the first four are kept (asking for four only would be a different, separable
// change: variant TB' of report 11).
func (fe *frontendServer) recommendationsBatch(ctx context.Context, userID string, productIDs []string) ([]*pb.Product, error) {
	ids, err := fe.recommendationIDs(ctx, userID, productIDs)
	if err != nil {
		return nil, err
	}
	out, err := fe.getProductsByID(ctx, ids)
	if err != nil {
		return nil, errors.Wrap(err, "failed to get recommended product info (batch)")
	}
	return primerosCuatro(out), nil
}

func primerosCuatro(ps []*pb.Product) []*pb.Product {
	if len(ps) > 4 {
		return ps[:4] // take only first four to fit the UI
	}
	return ps
}

// cartProductsBatch is the cart page with flag lote: the products of the cart items and
// the recommended products in one GetProducts. The recommendations stay non-critical
// (a failed ListRecommendations leaves them empty, as upstream); a failed GetProducts
// fails the page, which upstream does only for the cart items: the partial-failure
// semantics of the individual reads is what R2 gives up (catalogue, R2 compromises).
func (fe *frontendServer) cartProductsBatch(ctx context.Context, userID string, cart []*pb.CartItem) ([]*pb.Product, []*pb.Product, error, error) {
	recIDs, recErr := fe.recommendationIDs(ctx, userID, cartIDs(cart))
	ids := append(cartIDs(cart), recIDs...)
	ps, err := fe.getProductsByID(ctx, ids)
	if err != nil {
		return nil, nil, recErr, err
	}
	if len(ps) != len(ids) {
		return nil, nil, recErr, errors.Errorf("GetProducts returned %d products for %d ids", len(ps), len(ids))
	}
	return ps[:len(cart)], primerosCuatro(ps[len(cart):]), recErr, nil
}

// convertirEnProceso is Convert run in process (flag divisas_en_proceso).
func convertirEnProceso(m *pb.Money, a string) *pb.Money {
	u, n := divisas.Convertir(m.GetUnits(), m.GetNanos(), m.GetCurrencyCode(), a)
	return &pb.Money{CurrencyCode: a, Units: u, Nanos: n}
}
