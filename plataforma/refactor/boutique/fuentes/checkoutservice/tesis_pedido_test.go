package main

// tesis_pedido_test.go (thesis, campaigns B2 and B3): PlaceOrder with a two-item cart in
// EUR, against in-process fakes behind one gRPC server that counts calls per service.
// Checks the checkoutservice side of report 11 §5.1 (2 -> 1 calls to
// productcatalogservice with lote, 3 -> 0 to currencyservice in process, the other edges
// unchanged) and that the order (items, costs, shipping) is the same in the four
// variants once the order id is cleared.

import (
	"context"
	"fmt"
	"net"
	"strings"
	"sync"
	"testing"

	"github.com/GoogleCloudPlatform/microservices-demo/src/checkoutservice/divisas"
	pb "github.com/GoogleCloudPlatform/microservices-demo/src/checkoutservice/genproto"
	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"
	"google.golang.org/grpc/test/bufconn"
	"google.golang.org/protobuf/proto"
)

var tesisPrecios = map[string][2]int64{"0PUK6V6EV0": {18, 990000000}, "1YMWWN1N4O": {109, 990000000}}

type tesisFalsos struct {
	pb.UnimplementedProductCatalogServiceServer
	pb.UnimplementedCurrencyServiceServer
	pb.UnimplementedCartServiceServer
	pb.UnimplementedShippingServiceServer
	pb.UnimplementedPaymentServiceServer
	pb.UnimplementedEmailServiceServer
}

func (tesisFalsos) GetProduct(_ context.Context, r *pb.GetProductRequest) (*pb.Product, error) {
	p := tesisPrecios[r.Id]
	return &pb.Product{Id: r.Id, PriceUsd: &pb.Money{CurrencyCode: "USD", Units: p[0], Nanos: int32(p[1])}}, nil
}
func (f tesisFalsos) GetProducts(ctx context.Context, r *pb.GetProductsRequest) (*pb.ListProductsResponse, error) {
	out := &pb.ListProductsResponse{}
	for _, id := range r.Ids {
		p, _ := f.GetProduct(ctx, &pb.GetProductRequest{Id: id})
		out.Products = append(out.Products, p)
	}
	return out, nil
}
func (tesisFalsos) Convert(_ context.Context, r *pb.CurrencyConversionRequest) (*pb.Money, error) {
	u, n := divisas.Convertir(r.From.Units, r.From.Nanos, r.From.CurrencyCode, r.ToCode)
	return &pb.Money{CurrencyCode: r.ToCode, Units: u, Nanos: n}, nil
}
func (tesisFalsos) GetCart(context.Context, *pb.GetCartRequest) (*pb.Cart, error) {
	return &pb.Cart{Items: []*pb.CartItem{{ProductId: "0PUK6V6EV0", Quantity: 1}, {ProductId: "1YMWWN1N4O", Quantity: 1}}}, nil
}
func (tesisFalsos) EmptyCart(context.Context, *pb.EmptyCartRequest) (*pb.Empty, error) { return &pb.Empty{}, nil }
func (tesisFalsos) GetQuote(context.Context, *pb.GetQuoteRequest) (*pb.GetQuoteResponse, error) {
	return &pb.GetQuoteResponse{CostUsd: &pb.Money{CurrencyCode: "USD", Units: 8, Nanos: 990000000}}, nil
}
func (tesisFalsos) ShipOrder(context.Context, *pb.ShipOrderRequest) (*pb.ShipOrderResponse, error) {
	return &pb.ShipOrderResponse{TrackingId: "XX-1"}, nil
}
func (tesisFalsos) Charge(context.Context, *pb.ChargeRequest) (*pb.ChargeResponse, error) {
	return &pb.ChargeResponse{TransactionId: "t"}, nil
}
func (tesisFalsos) SendOrderConfirmation(context.Context, *pb.SendOrderConfirmationRequest) (*pb.Empty, error) {
	return &pb.Empty{}, nil
}

func TestTesisPedidoLlamadasYEquivalencia(t *testing.T) {
	defer func() { tesisLote.Store(false); tesisDivisas.Store(false) }()
	var mu sync.Mutex
	cuenta := map[string]int{}
	lis := bufconn.Listen(1 << 20)
	srv := grpc.NewServer(grpc.UnaryInterceptor(func(ctx context.Context, req interface{}, info *grpc.UnaryServerInfo, h grpc.UnaryHandler) (interface{}, error) {
		mu.Lock()
		cuenta[strings.TrimPrefix(strings.Split(info.FullMethod, "/")[1], "hipstershop.")]++
		mu.Unlock()
		return h(ctx, req)
	}))
	f := tesisFalsos{}
	pb.RegisterProductCatalogServiceServer(srv, f)
	pb.RegisterCurrencyServiceServer(srv, f)
	pb.RegisterCartServiceServer(srv, f)
	pb.RegisterShippingServiceServer(srv, f)
	pb.RegisterPaymentServiceServer(srv, f)
	pb.RegisterEmailServiceServer(srv, f)
	go srv.Serve(lis)
	defer srv.Stop()
	conn, err := grpc.NewClient("passthrough:///falsos",
		grpc.WithContextDialer(func(context.Context, string) (net.Conn, error) { return lis.Dial() }),
		grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		t.Fatal(err)
	}
	defer conn.Close()
	cs := &checkoutService{productCatalogSvcConn: conn, cartSvcConn: conn, currencySvcConn: conn,
		shippingSvcConn: conn, emailSvcConn: conn, paymentSvcConn: conn}
	esperado := map[[2]bool]string{
		{false, false}: "map[CartService:2 CurrencyService:3 EmailService:1 PaymentService:1 ProductCatalogService:2 ShippingService:2]",
		{true, false}:  "map[CartService:2 CurrencyService:3 EmailService:1 PaymentService:1 ProductCatalogService:1 ShippingService:2]",
		{false, true}:  "map[CartService:2 EmailService:1 PaymentService:1 ProductCatalogService:2 ShippingService:2]",
		{true, true}:   "map[CartService:2 EmailService:1 PaymentService:1 ProductCatalogService:1 ShippingService:2]",
	}
	var referencia *pb.OrderResult
	for _, v := range [][2]bool{{false, false}, {true, false}, {false, true}, {true, true}} {
		tesisLote.Store(v[0])
		tesisDivisas.Store(v[1])
		mu.Lock()
		cuenta = map[string]int{}
		mu.Unlock()
		resp, err := cs.PlaceOrder(context.Background(), &pb.PlaceOrderRequest{UserId: "u", UserCurrency: "EUR",
			Address: &pb.Address{StreetAddress: "s"}, Email: "e", CreditCard: &pb.CreditCardInfo{}})
		if err != nil {
			t.Fatal(err)
		}
		mu.Lock()
		got := fmt.Sprint(cuenta)
		mu.Unlock()
		if got != esperado[v] {
			t.Errorf("lote=%v divisas_en_proceso=%v: calls %s, want %s", v[0], v[1], got, esperado[v])
		}
		orden := resp.Order
		orden.OrderId = ""
		if referencia == nil {
			referencia = orden
			t.Logf("order: %v", orden)
		} else if !proto.Equal(orden, referencia) {
			t.Errorf("lote=%v divisas_en_proceso=%v: order %v, untreated %v", v[0], v[1], orden, referencia)
		}
	}
	// B6: catalogo_en_proceso (the fakes' prices are those of the real catalogue for these
	// two products): no call to productcatalogservice and the same order.
	defer tesisCatEnProceso.Store(false)
	for _, lote := range []bool{false, true} {
		tesisLote.Store(lote)
		tesisDivisas.Store(false)
		tesisCatEnProceso.Store(true)
		mu.Lock()
		cuenta = map[string]int{}
		mu.Unlock()
		resp, err := cs.PlaceOrder(context.Background(), &pb.PlaceOrderRequest{UserId: "u", UserCurrency: "EUR",
			Address: &pb.Address{StreetAddress: "s"}, Email: "e", CreditCard: &pb.CreditCardInfo{}})
		if err != nil {
			t.Fatal(err)
		}
		mu.Lock()
		got := fmt.Sprint(cuenta)
		mu.Unlock()
		if want := "map[CartService:2 CurrencyService:3 EmailService:1 PaymentService:1 ShippingService:2]"; got != want {
			t.Errorf("catalogo_en_proceso lote=%v: calls %s, want %s", lote, got, want)
		}
		orden := resp.Order
		orden.OrderId = ""
		if !proto.Equal(orden, referencia) {
			t.Errorf("catalogo_en_proceso lote=%v: order %v, untreated %v", lote, orden, referencia)
		}
	}
}
