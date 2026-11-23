package api

// Thesis, flagged image: the server span of every request carries the pod name
// (k8s.pod.name = HOSTNAME), the instance the diagnosis platform reads. Only the
// tag is added; with tracing off the tracer is a no-op and so is the tag.

import (
	"context"
	"net/http"
	"os"

	stdopentracing "github.com/opentracing/opentracing-go"
)

var instancia = os.Getenv("HOSTNAME")

// etiquetarInstancia runs after opentracing.FromHTTPRequest in the same
// ServerBefore (go-kit replaces, not appends, the list of request functions).
func etiquetarInstancia(ctx context.Context, _ *http.Request) context.Context {
	if instancia == "" {
		return ctx
	}
	if span := stdopentracing.SpanFromContext(ctx); span != nil {
		span.SetTag("k8s.pod.name", instancia)
	}
	return ctx
}
