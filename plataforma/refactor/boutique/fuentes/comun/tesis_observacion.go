package main

// tesis_observacion.go (thesis, campaign B1): gRPC payload sizes on the spans.
//
// otelgrpc >= v0.67.0 no longer records message sizes, not even with WithMessageEvents
// (its InPayload and OutPayload cases are empty). This stats.Handler wraps the otelgrpc
// handler and, on every RPC whose span is recording, adds to that span:
//
//	rpc.request.size    sum of the uncompressed payload lengths of the request messages
//	rpc.response.size   the same for the response messages (stats Length: no gRPC or
//	                    HTTP/2 framing; Online Boutique does not compress)
//	rpc.request.hash    first 16 hex digits of the SHA-256 of the first request message,
//	                    serialized deterministically (the read key)
//	rpc.response.hash   the same for the first response message (the response print)
//	k8s.pod.name        HOSTNAME, on server spans only (the instance that answered)
//
// Independently of tracing, every client RPC that ends is counted by full method name;
// GET /admin/llamadas (tesis_banderas.go) returns the counters, so that a campaign window
// can check the calls per journey with tracing off (one atomic add per RPC, the same in
// every arm).
//
// The names are project attributes, not current semantic conventions (semconv v1.40
// dropped the RPC sizes). The attributes are written when *stats.End arrives and before
// it is handed to otelgrpc, which ends the span there. With tracing off the span is not
// recording, TagRPC adds nothing and HandleRPC only delegates: the behaviour and the
// cost of the service are those of upstream.

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"os"
	"sync"
	"sync/atomic"

	"go.opentelemetry.io/otel/attribute"
	"go.opentelemetry.io/otel/trace"
	"google.golang.org/grpc/stats"
	"google.golang.org/protobuf/proto"
)

var tesisInstancia = os.Getenv("HOSTNAME")

type tesisObservacion struct {
	siguiente stats.Handler
}

// conTamanos wraps an otelgrpc client or server handler.
func conTamanos(h stats.Handler) stats.Handler { return &tesisObservacion{siguiente: h} }

type tesisClaveAcumulado struct{}
type tesisClaveMetodo struct{}

// tesisLlamadas counts the client RPCs that ended, by full method name.
var tesisLlamadas sync.Map // string -> *atomic.Int64

func tesisContar(metodo string) {
	c, ok := tesisLlamadas.Load(metodo)
	if !ok {
		c, _ = tesisLlamadas.LoadOrStore(metodo, new(atomic.Int64))
	}
	c.(*atomic.Int64).Add(1)
}

// tesisContadores is a copy of the counters.
func tesisContadores() map[string]int64 {
	out := map[string]int64{}
	tesisLlamadas.Range(func(k, v any) bool {
		out[k.(string)] = v.(*atomic.Int64).Load()
		return true
	})
	return out
}

type tesisAcumulado struct {
	mu                   sync.Mutex
	peticion, respuesta  int64
	hashPet, hashResp    string
}

func tesisHuella(m any) string {
	msg, ok := m.(proto.Message)
	if !ok {
		return ""
	}
	b, err := proto.MarshalOptions{Deterministic: true}.Marshal(msg)
	if err != nil {
		return ""
	}
	h := sha256.Sum256(b)
	return hex.EncodeToString(h[:8])
}

func (o *tesisObservacion) TagRPC(ctx context.Context, info *stats.RPCTagInfo) context.Context {
	ctx = o.siguiente.TagRPC(ctx, info)
	if info.FullMethodName != "" {
		ctx = context.WithValue(ctx, tesisClaveMetodo{}, info.FullMethodName)
	}
	if !trace.SpanFromContext(ctx).IsRecording() {
		return ctx
	}
	return context.WithValue(ctx, tesisClaveAcumulado{}, &tesisAcumulado{})
}

func (o *tesisObservacion) HandleRPC(ctx context.Context, s stats.RPCStats) {
	if fin, ok := s.(*stats.End); ok && fin.Client {
		if m, ok := ctx.Value(tesisClaveMetodo{}).(string); ok {
			tesisContar(m)
		}
	}
	if a, ok := ctx.Value(tesisClaveAcumulado{}).(*tesisAcumulado); ok {
		switch v := s.(type) {
		case *stats.OutPayload:
			// Client side: a request message. Server side: a response message.
			a.mu.Lock()
			if v.Client {
				a.peticion += int64(v.Length)
				if a.hashPet == "" {
					a.hashPet = tesisHuella(v.Payload)
				}
			} else {
				a.respuesta += int64(v.Length)
				if a.hashResp == "" {
					a.hashResp = tesisHuella(v.Payload)
				}
			}
			a.mu.Unlock()
		case *stats.InPayload:
			a.mu.Lock()
			if v.Client {
				a.respuesta += int64(v.Length)
				if a.hashResp == "" {
					a.hashResp = tesisHuella(v.Payload)
				}
			} else {
				a.peticion += int64(v.Length)
				if a.hashPet == "" {
					a.hashPet = tesisHuella(v.Payload)
				}
			}
			a.mu.Unlock()
		case *stats.End:
			span := trace.SpanFromContext(ctx)
			if span.IsRecording() {
				a.mu.Lock()
				attrs := []attribute.KeyValue{
					attribute.Int64("rpc.request.size", a.peticion),
					attribute.Int64("rpc.response.size", a.respuesta),
				}
				if a.hashPet != "" {
					attrs = append(attrs, attribute.String("rpc.request.hash", a.hashPet))
				}
				if a.hashResp != "" {
					attrs = append(attrs, attribute.String("rpc.response.hash", a.hashResp))
				}
				a.mu.Unlock()
				if !v.Client && tesisInstancia != "" {
					attrs = append(attrs, attribute.String("k8s.pod.name", tesisInstancia))
				}
				span.SetAttributes(attrs...)
			}
		}
	}
	o.siguiente.HandleRPC(ctx, s)
}

func (o *tesisObservacion) TagConn(ctx context.Context, info *stats.ConnTagInfo) context.Context {
	return o.siguiente.TagConn(ctx, info)
}

func (o *tesisObservacion) HandleConn(ctx context.Context, s stats.ConnStats) {
	o.siguiente.HandleConn(ctx, s)
}
