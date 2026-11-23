package catalogo

import (
	"compress/gzip"
	"encoding/base64"
	"encoding/json"
	"os"
	"testing"

	pb "MODULO/genproto"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/proto"
)

// testdata/oraculo.json.gz: the answers of the real productcatalogservice of the thesis
// images (ListProducts, GetProduct of every id, and the error for an unknown id),
// serialized and base64-encoded (plataforma/refactor/boutique/oraculo/catalogo.py).
type oraculo struct {
	ListProducts string            `json:"ListProducts"`
	GetProduct   map[string]string `json:"GetProduct"`
	Desconocido  struct {
		Id      string `json:"id"`
		Codigo  string `json:"codigo"`
		Mensaje string `json:"mensaje"`
	} `json:"desconocido"`
}

func TestTesisCatalogoIgualAlServicio(t *testing.T) {
	f, err := os.Open("testdata/oraculo.json.gz")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	gz, err := gzip.NewReader(f)
	if err != nil {
		t.Fatal(err)
	}
	var o oraculo
	if err := json.NewDecoder(gz).Decode(&o); err != nil {
		t.Fatal(err)
	}
	b, _ := base64.StdEncoding.DecodeString(o.ListProducts)
	servicio := &pb.ListProductsResponse{}
	if err := proto.Unmarshal(b, servicio); err != nil {
		t.Fatal(err)
	}
	ps, err := Lista()
	if err != nil {
		t.Fatal(err)
	}
	if !proto.Equal(servicio, &pb.ListProductsResponse{Products: ps}) {
		t.Fatal("ListProducts differs from the service")
	}
	if len(o.GetProduct) != len(ps) {
		t.Fatalf("%d GetProduct answers for %d products", len(o.GetProduct), len(ps))
	}
	for id, b64 := range o.GetProduct {
		b, _ := base64.StdEncoding.DecodeString(b64)
		uno := &pb.Product{}
		if err := proto.Unmarshal(b, uno); err != nil {
			t.Fatal(err)
		}
		p, err := Producto(id)
		if err != nil || !proto.Equal(uno, p) {
			t.Fatalf("GetProduct(%s) differs from the service: %v", id, err)
		}
	}
	_, err = Producto(o.Desconocido.Id)
	if s, _ := status.FromError(err); s.Code() != codes.NotFound || s.Code().String() != o.Desconocido.Codigo || s.Message() != o.Desconocido.Mensaje {
		t.Fatalf("unknown id: %v, the service answers %s %q", err, o.Desconocido.Codigo, o.Desconocido.Mensaje)
	}
	ids, _ := Ids()
	lote, err := Productos(append(ids, ids[0]))
	if err != nil || len(lote) != len(ids)+1 || !proto.Equal(lote[len(ids)], ps[0]) {
		t.Fatal("Productos")
	}
	t.Logf("in-process catalogue equal to the service: ListProducts, %d GetProduct and NotFound", len(o.GetProduct))
}
