package main

// tesis_viaje_test.go (thesis, campaigns B2 and B3): the declared journey of
// viaje_boutique.py run against the real frontend handlers, with in-process fakes of the
// other services behind one gRPC server that counts calls per method. For every
// combination of the flags it checks the calls per journey predicted by report 11
// (frontend side: 33 -> 10 to productcatalogservice with lote, 22 -> 0 to
// currencyservice in process, the other edges unchanged) and that every page is the
// same, byte for byte once request and session ids are masked, in the four variants.
// The fakes are deterministic: recommendations and ads do not change between runs.

import (
	"context"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/http/cookiejar"
	"net/http/httptest"
	"net/url"
	"regexp"
	"strings"
	"sync"
	"testing"

	"github.com/GoogleCloudPlatform/microservices-demo/src/frontend/catalogo"
	"github.com/GoogleCloudPlatform/microservices-demo/src/frontend/divisas"
	pb "github.com/GoogleCloudPlatform/microservices-demo/src/frontend/genproto"
	"github.com/gorilla/mux"
	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/credentials/insecure"
	"google.golang.org/grpc/status"
	"google.golang.org/grpc/test/bufconn"
)

// The catalogue of v0.10.7 (ids and prices of products.json; names are placeholders).
var tesisCatalogo = map[string][2]int64{
	"OLJCESPC7Z": {19, 990000000}, "66VCHSJNUP": {18, 990000000}, "1YMWWN1N4O": {109, 990000000},
	"L9ECAV7KIM": {89, 990000000}, "2ZYFJ3GM2N": {24, 990000000}, "0PUK6V6EV0": {18, 990000000},
	"LS4PSXUNUM": {18, 490000000}, "9SIQT8TOJO": {5, 490000000}, "6E92ZMYYFZ": {8, 990000000},
}
var tesisOrden = []string{"0PUK6V6EV0", "1YMWWN1N4O", "2ZYFJ3GM2N", "66VCHSJNUP", "6E92ZMYYFZ",
	"9SIQT8TOJO", "L9ECAV7KIM", "LS4PSXUNUM", "OLJCESPC7Z"}

// tesisConCatalogoReal (B6): the fakes answer with package catalogo, the real catalogue in
// the order of products.json, so that the in-process path can be compared page by page.
var tesisConCatalogoReal bool

func tesisProducto(id string) *pb.Product {
	if tesisConCatalogoReal {
		p, _ := catalogo.Producto(id)
		return p
	}
	p := tesisCatalogo[id]
	return &pb.Product{Id: id, Name: "Producto " + id, Picture: "/static/img/products/" + id + ".jpg",
		Description: "d", Categories: []string{"c"}, PriceUsd: &pb.Money{CurrencyCode: "USD", Units: p[0], Nanos: int32(p[1])}}
}

type tesisFalsos struct {
	pb.UnimplementedProductCatalogServiceServer
	pb.UnimplementedCurrencyServiceServer
	pb.UnimplementedCartServiceServer
	pb.UnimplementedRecommendationServiceServer
	pb.UnimplementedShippingServiceServer
	pb.UnimplementedCheckoutServiceServer
	pb.UnimplementedAdServiceServer
	mu       sync.Mutex
	carritos map[string][]*pb.CartItem
}

func (f *tesisFalsos) ListProducts(context.Context, *pb.Empty) (*pb.ListProductsResponse, error) {
	if tesisConCatalogoReal {
		ps, err := catalogo.Lista()
		return &pb.ListProductsResponse{Products: ps}, err
	}
	out := &pb.ListProductsResponse{}
	for _, id := range tesisOrden {
		out.Products = append(out.Products, tesisProducto(id))
	}
	return out, nil
}
func (f *tesisFalsos) GetProduct(_ context.Context, r *pb.GetProductRequest) (*pb.Product, error) {
	if _, ok := tesisCatalogo[r.Id]; !ok {
		return nil, status.Errorf(codes.NotFound, "no product with ID %s", r.Id)
	}
	return tesisProducto(r.Id), nil
}
func (f *tesisFalsos) GetProducts(ctx context.Context, r *pb.GetProductsRequest) (*pb.ListProductsResponse, error) {
	out := &pb.ListProductsResponse{}
	for _, id := range r.Ids {
		p, err := f.GetProduct(ctx, &pb.GetProductRequest{Id: id})
		if err != nil {
			return nil, err
		}
		out.Products = append(out.Products, p)
	}
	return out, nil
}
func (f *tesisFalsos) GetSupportedCurrencies(context.Context, *pb.Empty) (*pb.GetSupportedCurrenciesResponse, error) {
	return &pb.GetSupportedCurrenciesResponse{CurrencyCodes: divisas.Codigos()}, nil
}
func (f *tesisFalsos) Convert(_ context.Context, r *pb.CurrencyConversionRequest) (*pb.Money, error) {
	u, n := divisas.Convertir(r.From.Units, r.From.Nanos, r.From.CurrencyCode, r.ToCode)
	return &pb.Money{CurrencyCode: r.ToCode, Units: u, Nanos: n}, nil
}
func (f *tesisFalsos) AddItem(_ context.Context, r *pb.AddItemRequest) (*pb.Empty, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	for _, it := range f.carritos[r.UserId] {
		if it.ProductId == r.Item.ProductId {
			it.Quantity += r.Item.Quantity
			return &pb.Empty{}, nil
		}
	}
	f.carritos[r.UserId] = append(f.carritos[r.UserId], &pb.CartItem{ProductId: r.Item.ProductId, Quantity: r.Item.Quantity})
	return &pb.Empty{}, nil
}
func (f *tesisFalsos) GetCart(_ context.Context, r *pb.GetCartRequest) (*pb.Cart, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	return &pb.Cart{UserId: r.UserId, Items: f.carritos[r.UserId]}, nil
}
func (f *tesisFalsos) EmptyCart(_ context.Context, r *pb.EmptyCartRequest) (*pb.Empty, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	delete(f.carritos, r.UserId)
	return &pb.Empty{}, nil
}

// ListRecommendations: up to five catalogue ids not in the request, in a fixed order.
func (f *tesisFalsos) ListRecommendations(_ context.Context, r *pb.ListRecommendationsRequest) (*pb.ListRecommendationsResponse, error) {
	fuera := map[string]bool{}
	for _, id := range r.ProductIds {
		fuera[id] = true
	}
	out := &pb.ListRecommendationsResponse{}
	for _, id := range tesisOrden {
		if !fuera[id] && len(out.ProductIds) < 5 {
			out.ProductIds = append(out.ProductIds, id)
		}
	}
	return out, nil
}
func (f *tesisFalsos) GetQuote(context.Context, *pb.GetQuoteRequest) (*pb.GetQuoteResponse, error) {
	return &pb.GetQuoteResponse{CostUsd: &pb.Money{CurrencyCode: "USD", Units: 8, Nanos: 990000000}}, nil
}
func (f *tesisFalsos) PlaceOrder(ctx context.Context, r *pb.PlaceOrderRequest) (*pb.PlaceOrderResponse, error) {
	cart, _ := f.GetCart(ctx, &pb.GetCartRequest{UserId: r.UserId})
	res := &pb.OrderResult{OrderId: "00000000-0000-0000-0000-000000000001", ShippingTrackingId: "XX-1",
		ShippingCost: &pb.Money{CurrencyCode: r.UserCurrency, Units: 8, Nanos: 0}, ShippingAddress: r.Address}
	for _, it := range cart.Items {
		res.Items = append(res.Items, &pb.OrderItem{Item: it, Cost: &pb.Money{CurrencyCode: r.UserCurrency, Units: 1}})
	}
	f.EmptyCart(ctx, &pb.EmptyCartRequest{UserId: r.UserId})
	return &pb.PlaceOrderResponse{Order: res}, nil
}
func (f *tesisFalsos) GetAds(context.Context, *pb.AdRequest) (*pb.AdResponse, error) {
	return &pb.AdResponse{Ads: []*pb.Ad{{RedirectUrl: "/product/OLJCESPC7Z", Text: "anuncio"}}}, nil
}

type tesisContador struct {
	mu sync.Mutex
	n  map[string]int
}

func (c *tesisContador) interceptar(ctx context.Context, req interface{}, info *grpc.UnaryServerInfo, h grpc.UnaryHandler) (interface{}, error) {
	c.mu.Lock()
	c.n[info.FullMethod]++
	c.mu.Unlock()
	return h(ctx, req)
}

func (c *tesisContador) porServicio() map[string]int {
	c.mu.Lock()
	defer c.mu.Unlock()
	out := map[string]int{}
	for m, n := range c.n {
		s := strings.TrimPrefix(strings.Split(m, "/")[1], "hipstershop.")
		out[s] += n
	}
	return out
}

func tesisFrontend(t *testing.T) (*httptest.Server, *tesisContador, func()) {
	cont := &tesisContador{n: map[string]int{}}
	lis := bufconn.Listen(1 << 20)
	srv := grpc.NewServer(grpc.UnaryInterceptor(cont.interceptar))
	f := &tesisFalsos{carritos: map[string][]*pb.CartItem{}}
	pb.RegisterProductCatalogServiceServer(srv, f)
	pb.RegisterCurrencyServiceServer(srv, f)
	pb.RegisterCartServiceServer(srv, f)
	pb.RegisterRecommendationServiceServer(srv, f)
	pb.RegisterShippingServiceServer(srv, f)
	pb.RegisterCheckoutServiceServer(srv, f)
	pb.RegisterAdServiceServer(srv, f)
	go srv.Serve(lis)
	conn, err := grpc.NewClient("passthrough:///falsos",
		grpc.WithContextDialer(func(context.Context, string) (net.Conn, error) { return lis.Dial() }),
		grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		t.Fatal(err)
	}
	fe := &frontendServer{productCatalogSvcConn: conn, currencySvcConn: conn, cartSvcConn: conn,
		recommendationSvcConn: conn, checkoutSvcConn: conn, shippingSvcConn: conn, adSvcConn: conn}
	r := mux.NewRouter()
	r.HandleFunc("/", fe.homeHandler).Methods(http.MethodGet)
	r.HandleFunc("/product/{id}", fe.productHandler).Methods(http.MethodGet)
	r.HandleFunc("/cart", fe.viewCartHandler).Methods(http.MethodGet)
	r.HandleFunc("/cart", fe.addToCartHandler).Methods(http.MethodPost)
	r.HandleFunc("/cart/checkout", fe.placeOrderHandler).Methods(http.MethodPost)
	var h http.Handler = &logHandler{log: log, next: r}
	h = ensureSessionID(h)
	ts := httptest.NewServer(h)
	return ts, cont, func() { ts.Close(); conn.Close(); srv.Stop() }
}

var tesisMascara = regexp.MustCompile(`[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}`)

// tesisViaje runs the journey of viaje_boutique.py (p1, p2, EUR) and returns the pages.
func tesisViaje(t *testing.T, base, p1, p2 string) []string {
	jar, _ := cookiejar.New(nil)
	u, _ := url.Parse(base)
	jar.SetCookies(u, []*http.Cookie{{Name: "shop_session-id", Value: "00000000-0000-4000-8000-000000000001"},
		{Name: "shop_currency", Value: "EUR"}})
	cli := &http.Client{Jar: jar, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	form := url.Values{"email": {"someone@example.com"}, "street_address": {"1600 Amphitheatre Parkway"},
		"zip_code": {"94043"}, "city": {"Mountain View"}, "state": {"CA"}, "country": {"United States"},
		"credit_card_number": {"4432801561520454"}, "credit_card_expiration_month": {"1"},
		"credit_card_expiration_year": {"2030"}, "credit_card_cvv": {"672"}}
	pasos := []struct {
		metodo, ruta string
		datos        url.Values
	}{
		{"GET", "/", nil}, {"GET", "/product/" + p1, nil}, {"POST", "/cart", url.Values{"product_id": {p1}, "quantity": {"1"}}},
		{"GET", "/cart", nil}, {"GET", "/product/" + p2, nil}, {"POST", "/cart", url.Values{"product_id": {p2}, "quantity": {"1"}}},
		{"GET", "/cart", nil}, {"POST", "/cart/checkout", form},
	}
	var paginas []string
	for _, p := range pasos {
		var resp *http.Response
		var err error
		if p.datos == nil {
			resp, err = cli.Get(base + p.ruta)
		} else {
			resp, err = cli.PostForm(base+p.ruta, p.datos)
		}
		if err != nil {
			t.Fatal(err)
		}
		b, _ := io.ReadAll(resp.Body)
		resp.Body.Close()
		if resp.StatusCode >= 400 {
			t.Fatalf("%s %s: %d\n%s", p.metodo, p.ruta, resp.StatusCode, b)
		}
		paginas = append(paginas, fmt.Sprintf("%d\n%s", resp.StatusCode, tesisMascara.ReplaceAllString(string(b), "<id>")))
	}
	return paginas
}

func TestTesisLlamadasPorViajeYEquivalencia(t *testing.T) {
	defer func() { tesisLote.Store(false); tesisDivisas.Store(false) }()
	// Frontend side of report 11 §5.1 (the checkoutservice edges are not here).
	esperado := map[[2]bool]map[string]int{
		{false, false}: {"ProductCatalogService": 33, "CurrencyService": 22, "CartService": 7, "RecommendationService": 5, "AdService": 3, "ShippingService": 2, "CheckoutService": 1},
		{true, false}:  {"ProductCatalogService": 10, "CurrencyService": 22, "CartService": 7, "RecommendationService": 5, "AdService": 3, "ShippingService": 2, "CheckoutService": 1},
		{false, true}:  {"ProductCatalogService": 33, "CartService": 7, "RecommendationService": 5, "AdService": 3, "ShippingService": 2, "CheckoutService": 1},
		{true, true}:   {"ProductCatalogService": 10, "CartService": 7, "RecommendationService": 5, "AdService": 3, "ShippingService": 2, "CheckoutService": 1},
	}
	var referencia []string
	for _, v := range [][2]bool{{false, false}, {true, false}, {false, true}, {true, true}} {
		tesisLote.Store(v[0])
		tesisDivisas.Store(v[1])
		ts, cont, cerrar := tesisFrontend(t)
		paginas := tesisViaje(t, ts.URL, "0PUK6V6EV0", "1YMWWN1N4O")
		got := cont.porServicio()
		cerrar()
		if fmt.Sprint(got) != fmt.Sprint(esperado[v]) {
			t.Errorf("lote=%v divisas_en_proceso=%v: calls %v, want %v", v[0], v[1], got, esperado[v])
		}
		total := 0
		for _, n := range got {
			total += n
		}
		t.Logf("lote=%v divisas_en_proceso=%v: %d frontend calls per journey %v", v[0], v[1], total, got)
		if referencia == nil {
			referencia = paginas
			if !strings.Contains(paginas[7], "Your order is complete!") {
				t.Fatal("no order page")
			}
			continue
		}
		for i := range paginas {
			if paginas[i] != referencia[i] {
				t.Errorf("lote=%v divisas_en_proceso=%v: page %d differs from the untreated one", v[0], v[1], i+1)
			}
		}
	}
}
