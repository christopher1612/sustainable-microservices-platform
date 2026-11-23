// Field projection proxy for the user service (R4).
//
// A GET on /customers/{id}, /addresses/{id} or /cards/{id} that carries
// ?campos=a,b,c returns only those top-level fields plus the HAL self link,
// which is the resource identity. Any other request, including the same GET
// without campos, is proxied unchanged to the original process on port 8084.
package main

import (
	"encoding/json"
	"io"
	"log"
	"net/http"
	"net/http/httputil"
	"net/url"
	"os"
	"os/exec"
	"strings"
	"time"
)

var projectable = map[string]bool{"customers": true, "addresses": true, "cards": true}

func main() {
	original := exec.Command("/user", "-port=8084")
	original.Stdout = os.Stdout
	original.Stderr = os.Stderr
	if err := original.Start(); err != nil {
		log.Fatal(err)
	}
	upstream, err := url.Parse(env("UPSTREAM", "http://127.0.0.1:8084"))
	if err != nil {
		log.Fatal(err)
	}
	proxy := httputil.NewSingleHostReverseProxy(upstream)
	http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		fields, ok := projection(r)
		if !ok {
			proxy.ServeHTTP(w, r)
			return
		}
		status, contentType, body, err := fetch(upstream.String()+r.URL.Path, r.Header.Get("Accept"))
		if err != nil {
			log.Printf("projection %s: %v", r.URL.Path, err)
			http.Error(w, err.Error(), http.StatusBadGateway)
			return
		}
		if status != http.StatusOK {
			w.Header().Set("Content-Type", contentType)
			w.WriteHeader(status)
			w.Write(body)
			return
		}
		projected, err := project(body, fields)
		if err != nil {
			log.Printf("projection %s: %v", r.URL.Path, err)
			http.Error(w, err.Error(), http.StatusBadGateway)
			return
		}
		w.Header().Set("Content-Type", contentType)
		w.Write(projected)
	})
	log.Fatal(http.ListenAndServe(":"+env("PORT", "80"), nil))
}

// projection returns the requested fields when the request is a projectable GET.
func projection(r *http.Request) ([]string, bool) {
	if r.Method != http.MethodGet {
		return nil, false
	}
	raw := r.URL.Query().Get("campos")
	if raw == "" {
		return nil, false
	}
	parts := strings.Split(strings.Trim(r.URL.Path, "/"), "/")
	if len(parts) != 2 || !projectable[parts[0]] || parts[1] == "" {
		return nil, false
	}
	var fields []string
	for _, field := range strings.Split(raw, ",") {
		if field = strings.TrimSpace(field); field != "" {
			fields = append(fields, field)
		}
	}
	return fields, len(fields) > 0
}

// project keeps the listed top-level fields and the HAL self link.
func project(body []byte, fields []string) ([]byte, error) {
	doc := map[string]json.RawMessage{}
	if err := json.Unmarshal(body, &doc); err != nil {
		return nil, err
	}
	out := map[string]json.RawMessage{}
	for _, field := range fields {
		if value, ok := doc[field]; ok {
			out[field] = value
		}
	}
	if links, ok := doc["_links"]; ok {
		parsed := map[string]json.RawMessage{}
		if err := json.Unmarshal(links, &parsed); err == nil {
			if self, ok := parsed["self"]; ok {
				selfOnly, _ := json.Marshal(map[string]json.RawMessage{"self": self})
				out["_links"] = selfOnly
			}
		}
	}
	return json.Marshal(out)
}

func fetch(rawURL, accept string) (int, string, []byte, error) {
	request, err := http.NewRequest(http.MethodGet, rawURL, nil)
	if err != nil {
		return 0, "", nil, err
	}
	if accept != "" {
		request.Header.Set("Accept", accept)
	}
	client := http.Client{Timeout: 5 * time.Second}
	resp, err := client.Do(request)
	if err != nil {
		return 0, "", nil, err
	}
	defer resp.Body.Close()
	body, err := io.ReadAll(resp.Body)
	return resp.StatusCode, resp.Header.Get("Content-Type"), body, err
}

func env(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}
