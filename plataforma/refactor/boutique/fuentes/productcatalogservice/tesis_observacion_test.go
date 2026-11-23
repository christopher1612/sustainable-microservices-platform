package main

import (
	"context"
	"net"
	"testing"

	pb "github.com/GoogleCloudPlatform/microservices-demo/src/productcatalogservice/genproto"
	"go.opentelemetry.io/contrib/instrumentation/google.golang.org/grpc/otelgrpc"
	"go.opentelemetry.io/otel/attribute"
	"go.opentelemetry.io/otel/propagation"
	sdktrace "go.opentelemetry.io/otel/sdk/trace"
	"go.opentelemetry.io/otel/sdk/trace/tracetest"
	"go.opentelemetry.io/otel/trace/noop"
	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"
	"google.golang.org/grpc/stats"
	"google.golang.org/grpc/test/bufconn"
	"google.golang.org/protobuf/proto"
)

func tesisAtributos(s sdktrace.ReadOnlySpan) map[attribute.Key]attribute.Value {
	out := map[attribute.Key]attribute.Value{}
	for _, kv := range s.Attributes() {
		out[kv.Key] = kv.Value
	}
	return out
}

// A real gRPC round trip through the wrapped otelgrpc handlers, client and server: the
// span of each side carries the payload sizes (equal to proto.Size of the messages),
// the same hashes on both sides, and the instance on the server side only. This checks
// that the attributes are written before otelgrpc ends the span on *stats.End.
func TestTesisTamanosEnLosSpans(t *testing.T) {
	rec := tracetest.NewSpanRecorder()
	tp := sdktrace.NewTracerProvider(sdktrace.WithSpanProcessor(rec))
	prop := otelgrpc.WithPropagators(propagation.TraceContext{})
	tesisInstancia = "productcatalogservice-prueba"

	lis := bufconn.Listen(1 << 20)
	srv := grpc.NewServer(grpc.StatsHandler(conTamanos(otelgrpc.NewServerHandler(otelgrpc.WithTracerProvider(tp), prop))))
	p := tesisCatalogoReal(t)
	pb.RegisterProductCatalogServiceServer(srv, p)
	go srv.Serve(lis)
	defer srv.Stop()

	conn, err := grpc.NewClient("passthrough:///bufnet",
		grpc.WithContextDialer(func(context.Context, string) (net.Conn, error) { return lis.Dial() }),
		grpc.WithTransportCredentials(insecure.NewCredentials()),
		grpc.WithStatsHandler(conTamanos(otelgrpc.NewClientHandler(otelgrpc.WithTracerProvider(tp), prop))))
	if err != nil {
		t.Fatal(err)
	}
	defer conn.Close()
	req := &pb.GetProductsRequest{Ids: []string{"OLJCESPC7Z", "66VCHSJNUP", "OLJCESPC7Z"}}
	resp, err := pb.NewProductCatalogServiceClient(conn).GetProducts(context.Background(), req)
	if err != nil {
		t.Fatal(err)
	}
	if err := tp.ForceFlush(context.Background()); err != nil {
		t.Fatal(err)
	}
	spans := rec.Ended()
	if len(spans) != 2 {
		t.Fatalf("%d ended spans, want 2", len(spans))
	}
	var hashes []string
	for _, s := range spans {
		a := tesisAtributos(s)
		if got, want := a["rpc.request.size"].AsInt64(), int64(proto.Size(req)); got != want {
			t.Errorf("%v: request size %d, want %d", s.SpanKind(), got, want)
		}
		if got, want := a["rpc.response.size"].AsInt64(), int64(proto.Size(resp)); got != want {
			t.Errorf("%v: response size %d, want %d", s.SpanKind(), got, want)
		}
		hashes = append(hashes, a["rpc.request.hash"].AsString()+"/"+a["rpc.response.hash"].AsString())
		pod, hay := a["k8s.pod.name"]
		switch s.SpanKind().String() {
		case "server":
			if !hay || pod.AsString() != tesisInstancia {
				t.Errorf("server span without k8s.pod.name")
			}
		case "client":
			if hay {
				t.Errorf("client span with k8s.pod.name")
			}
		}
	}
	if hashes[0] != hashes[1] || len(hashes[0]) != 33 {
		t.Errorf("hashes %v", hashes)
	}
}

type tesisNulo struct{}

func (tesisNulo) TagRPC(ctx context.Context, _ *stats.RPCTagInfo) context.Context { return ctx }
func (tesisNulo) HandleRPC(context.Context, stats.RPCStats)                        {}
func (tesisNulo) TagConn(ctx context.Context, _ *stats.ConnTagInfo) context.Context { return ctx }
func (tesisNulo) HandleConn(context.Context, stats.ConnStats)                      {}

// With tracing off (no recording span) the wrapper adds nothing to the context.
func TestTesisSinTrazadoNoAcumula(t *testing.T) {
	h := conTamanos(otelgrpc.NewServerHandler(otelgrpc.WithTracerProvider(noop.NewTracerProvider())))
	ctx := h.TagRPC(context.Background(), &stats.RPCTagInfo{FullMethodName: "/x/y"})
	if ctx.Value(tesisClaveAcumulado{}) != nil {
		t.Fatal("accumulator with a non-recording span")
	}
	h2 := conTamanos(tesisNulo{})
	if h2.TagRPC(context.Background(), &stats.RPCTagInfo{}).Value(tesisClaveAcumulado{}) != nil {
		t.Fatal("accumulator without a span")
	}
}
