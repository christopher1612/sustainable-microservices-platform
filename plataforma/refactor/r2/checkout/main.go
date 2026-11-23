// Checkout proxy for the user service. One external read returns customer, address and card.
// The three existing reads stay on the original process. They are not new orders spans.
//
// POOL_IDLE_PER_HOST (Campaign 2, rule D11): when set to a positive integer, the
// proxy and the checkout reads share one http.Transport that keeps that many idle
// connections to the original process. Unset, the proxy behaves as before
// (DefaultTransport, two idle connections per host).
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
	"strconv"
	"strings"
	"time"
)

var client = &http.Client{Timeout: 5 * time.Second}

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
	if idle, err := strconv.Atoi(os.Getenv("POOL_IDLE_PER_HOST")); err == nil && idle > 0 {
		transport := http.DefaultTransport.(*http.Transport).Clone()
		transport.MaxIdleConns = idle
		transport.MaxIdleConnsPerHost = idle
		proxy.Transport = transport
		client = &http.Client{Timeout: 5 * time.Second, Transport: transport}
		log.Printf("shared transport, %d idle connections per host", idle)
	}
	http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		id, ok := checkoutID(r)
		if !ok {
			proxy.ServeHTTP(w, r)
			return
		}
		body, err := load(upstream.String(), id)
		if err != nil {
			log.Printf("checkout %s: %v", id, err)
			http.Error(w, err.Error(), http.StatusBadGateway)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(body)
	})
	log.Fatal(http.ListenAndServe(":"+env("PORT", "80"), nil))
}

func checkoutID(r *http.Request) (string, bool) {
	if r.Method != http.MethodGet {
		return "", false
	}
	parts := strings.Split(strings.Trim(r.URL.Path, "/"), "/")
	if len(parts) == 3 && parts[0] == "customers" && parts[2] == "checkout" && parts[1] != "" {
		return parts[1], true
	}
	return "", false
}

func load(upstream, id string) (map[string]any, error) {
	customer, err := getJSON(upstream + "/customers/" + id)
	if err != nil {
		return nil, err
	}
	addresses, err := getJSON(upstream + "/customers/" + id + "/addresses")
	if err != nil {
		return nil, err
	}
	cards, err := getJSON(upstream + "/customers/" + id + "/cards")
	if err != nil {
		return nil, err
	}
	return map[string]any{
		"customer": map[string]any{
			"id":        customer["id"],
			"firstName": customer["firstName"],
			"lastName":  customer["lastName"],
			"username":  customer["username"],
		},
		"address": firstEmbedded(addresses, "address"),
		"card":    firstEmbedded(cards, "card"),
	}, nil
}

func firstEmbedded(doc map[string]any, name string) any {
	embedded, _ := doc["_embedded"].(map[string]any)
	if embedded == nil {
		return map[string]any{}
	}
	rows, _ := embedded[name].([]any)
	if len(rows) == 0 {
		return map[string]any{}
	}
	return rows[0]
}

func getJSON(rawURL string) (map[string]any, error) {
	resp, err := client.Get(rawURL)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, err
	}
	if resp.StatusCode >= 300 {
		return nil, os.ErrInvalid
	}
	parsed := map[string]any{}
	if err := json.Unmarshal(body, &parsed); err != nil {
		return nil, err
	}
	return parsed, nil
}

func env(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}
