#!/bin/sh
# Fetch the dependencies of microservices-demo/user 0.4.7 at the commits pinned in its glide.lock.
# Generated from glide.lock (imports only, not testImports). Runs inside golang:1.7 with GOPATH=/go.
set -eu
fetch() {
  dest="/go/src/$1"
  mkdir -p "$dest"
  git -C "$dest" init -q
  git -C "$dest" fetch -q --depth 1 "$2" "$3"
  git -C "$dest" checkout -q FETCH_HEAD
}
fetch github.com/afex/hystrix-go https://github.com/afex/hystrix-go.git 39520ddd07a9d9a071d615f7476798659f5a3b89
fetch github.com/apache/thrift https://github.com/apache/thrift.git e0ccbd6e62e14f32d7c5fe0f9cec6eff3259b863
fetch github.com/beorn7/perks https://github.com/beorn7/perks.git 4c0e84591b9aa9e6dcfdf3e020114cd81f89d5f9
fetch github.com/davecgh/go-spew https://github.com/davecgh/go-spew.git 346938d642f2ec3594ed81d874461961cd0faa76
fetch github.com/eapache/go-resiliency https://github.com/eapache/go-resiliency.git b86b1ec0dd4209a588dc1285cdd471e73525c0b3
fetch github.com/eapache/go-xerial-snappy https://github.com/eapache/go-xerial-snappy.git bb955e01b9346ac19dc29eb16586c90ded99a98c
fetch github.com/eapache/queue https://github.com/eapache/queue.git 44cc805cf13205b55f69e14bcb69867d1ae92f98
fetch github.com/felixge/httpsnoop https://github.com/felixge/httpsnoop.git 287b56e9e314227d3113c7c6b434d31aec68089d
fetch github.com/go-kit/kit https://github.com/go-kit/kit.git fadad6fffe0466b19df9efd9acde5c9a52df5fa4
fetch github.com/go-logfmt/logfmt https://github.com/go-logfmt/logfmt.git d4327190ff838312623b09bfeb50d7c93c8d9c1d
fetch github.com/go-stack/stack https://github.com/go-stack/stack.git 100eb0c0a9c5b306ca2fb4f165df21d80ada4b82
fetch github.com/gogo/protobuf https://github.com/gogo/protobuf.git f9114dace7bd920b32f943b3c73fafbcbab2bf31
fetch github.com/golang/protobuf https://github.com/golang/protobuf.git 1f49d83d9aa00e6ce4fc8258c71cc7786aec968a
fetch github.com/golang/snappy https://github.com/golang/snappy.git d9eb7a3d35ec988b8585d4a0068e462c27d28380
fetch github.com/gorilla/context https://github.com/gorilla/context.git 08b5f424b9271eedf6f9f0ce86cb9396ed337a42
fetch github.com/gorilla/mux https://github.com/gorilla/mux.git cf79e51a62d8219d52060dfc1b4e810414ba2d15
fetch github.com/klauspost/crc32 https://github.com/klauspost/crc32.git cb6bfca970f6908083f26f39a79009d608efd5cd
fetch github.com/kr/logfmt https://github.com/kr/logfmt.git b84e30acd515aadc4b783ad4ff83aff3299bdfe0
fetch github.com/matttproud/golang_protobuf_extensions https://github.com/matttproud/golang_protobuf_extensions.git c12348ce28de40eed0136aa2b644d0ee0650e56c
fetch github.com/opentracing/opentracing-go https://github.com/opentracing/opentracing-go.git 5e5abf838007b08f96ae057bc182636a178da0b9
fetch github.com/openzipkin/zipkin-go-opentracing https://github.com/openzipkin/zipkin-go-opentracing.git 594640b9ef7e5c994e8d9499359d693c032d738c
fetch github.com/pierrec/lz4 https://github.com/pierrec/lz4.git 5c9560bfa9ace2bf86080bf40d46b34ae44604df
fetch github.com/pierrec/xxHash https://github.com/pierrec/xxHash.git 5a004441f897722c627870a981d02b29924215fa
fetch github.com/prometheus/client_golang https://github.com/prometheus/client_golang.git 5636dc67ae776adf5590da7349e70fbb9559972d
fetch github.com/prometheus/client_model https://github.com/prometheus/client_model.git fa8ad6fec33561be4280a8f0514318c79d7f6cb6
fetch github.com/prometheus/common https://github.com/prometheus/common.git 9a94032291f2192936512bab367bc45e77990d6a
fetch github.com/prometheus/procfs https://github.com/prometheus/procfs.git abf152e5f3e97f2fafac028d2cc06c1feb87ffa5
fetch github.com/rcrowley/go-metrics https://github.com/rcrowley/go-metrics.git 1f30fe9094a513ce4c700b9a54458bbb0c96996c
fetch github.com/Shopify/sarama https://github.com/Shopify/sarama.git 0fb560e5f7fbcaee2f75e3c34174320709f69944
fetch github.com/Sirupsen/logrus https://github.com/Sirupsen/logrus.git 10f801ebc38b33738c9d17d50860f484a0988ff5
fetch github.com/weaveworks/common https://github.com/weaveworks/common.git f94043b3da140c7a735b1f2f286d72d19014b200
fetch golang.org/x/net https://github.com/golang/net.git 7394c112eae4dba7e96bfcfe738e6373d61772b4
fetch golang.org/x/sys https://github.com/golang/sys.git 99f16d856c9836c42d24e7ab64ea72916925fa97
fetch google.golang.org/grpc https://github.com/grpc/grpc-go.git 50955793b0183f9de69bd78e2ec251cf20aab121
fetch gopkg.in/mgo.v2 https://github.com/go-mgo/mgo.git 3f83fa5005286a7fe593b055f0d7771a7dce4655
fetch gopkg.in/tomb.v2 https://github.com/go-tomb/tomb.git 14b3d72120e8d10ea6e6b7f87f7175734b1faab8
