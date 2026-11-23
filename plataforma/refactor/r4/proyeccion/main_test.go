package main

import (
	"encoding/json"
	"net/http/httptest"
	"reflect"
	"testing"
)

const customer = `{"firstName":"Carga","lastName":"01","username":"carga-01","id":"6aef","_links":{"addresses":{"href":"http://user/customers/6aef/addresses"},"cards":{"href":"http://user/customers/6aef/cards"},"customer":{"href":"http://user/customers/6aef"},"self":{"href":"http://user/customers/6aef"}}}`

func TestProjectKeepsListedFieldsAndSelfLink(t *testing.T) {
	out, err := project([]byte(customer), []string{"firstName", "lastName", "username"})
	if err != nil {
		t.Fatal(err)
	}
	got := map[string]any{}
	json.Unmarshal(out, &got)
	want := map[string]any{
		"firstName": "Carga",
		"lastName":  "01",
		"username":  "carga-01",
		"_links":    map[string]any{"self": map[string]any{"href": "http://user/customers/6aef"}},
	}
	if !reflect.DeepEqual(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
	if len(out) >= len(customer) {
		t.Fatalf("projection did not shrink the body: %d >= %d", len(out), len(customer))
	}
}

func TestProjectIgnoresUnknownFields(t *testing.T) {
	out, _ := project([]byte(`{"a":1}`), []string{"b"})
	if string(out) != `{}` {
		t.Fatalf("got %s", out)
	}
}

func TestProjectionOnlyAppliesToResourceGetsWithCampos(t *testing.T) {
	cases := []struct {
		method, target string
		ok             bool
	}{
		{"GET", "/customers/6aef?campos=firstName", true},
		{"GET", "/addresses/1?campos=street,city", true},
		{"GET", "/cards/1?campos=longNum", true},
		{"GET", "/customers/6aef", false},
		{"GET", "/customers/6aef/addresses?campos=street", false},
		{"POST", "/customers/6aef?campos=firstName", false},
		{"GET", "/login?campos=x", false},
		{"GET", "/cards/1?campos=", false},
	}
	for _, c := range cases {
		_, ok := projection(httptest.NewRequest(c.method, c.target, nil))
		if ok != c.ok {
			t.Errorf("%s %s: got %v, want %v", c.method, c.target, ok, c.ok)
		}
	}
}
