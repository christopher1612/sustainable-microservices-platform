package api

// checkout.go: the native R2 read of the user service (as tesis-user-r2n), used by
// orders when its flag agregacion is on.
//
// GET /customers/{id}/checkout?addressId=...&cardId=...
//
// One request returns the customer, the requested address and the requested card,
// read from MongoDB through the service's own session (db.DefaultDb): the same three
// finds by id that the original orders triggers with its three separate HTTP reads,
// and no read of the customer's address and card lists. Without addressId or cardId,
// the first address or card of the customer is used.
//
// Flagged image: with relleno_kib > 0 the customer carries the padding field "relleno"
// (only orders calls this route), the same 13 + 1024*relleno_kib bytes that the separate
// GET /customers/{id} of orders carries, so the aggregated and the separate reads move
// the same padding per order (campaign S6). The customer part is already reduced to four
// fields, as in tesis-user-r2n; R4 on this route (S6) is the projection that leaves the
// padding out: with flag proyeccion on and ?campos=... in the request (orders-x sends it
// when its own flag proyeccion is on), the customer goes without "relleno".

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"

	"github.com/go-kit/kit/endpoint"
	"github.com/gorilla/mux"
	"github.com/microservices-demo/user/db"
	"github.com/microservices-demo/user/users"
)

// ErrNoAddressOrCard is returned when the customer has no address or card to fall back on.
var ErrNoAddressOrCard = errors.New("Customer has no address or card")

type checkoutRequest struct {
	ID        string
	AddressID string
	CardID    string
	Relleno   string
}

type checkoutCustomer struct {
	ID        string `json:"id"`
	FirstName string `json:"firstName"`
	LastName  string `json:"lastName"`
	Username  string `json:"username"`
}

type checkoutCustomerRelleno struct {
	checkoutCustomer
	Relleno string `json:"relleno"`
}

type checkoutResponse struct {
	Customer interface{}   `json:"customer"`
	Address  users.Address `json:"address"`
	Card     users.Card    `json:"card"`
}

// MakeCheckoutEndpoint reads the customer, one address and one card by id.
func MakeCheckoutEndpoint() endpoint.Endpoint {
	return func(ctx context.Context, request interface{}) (interface{}, error) {
		req := request.(checkoutRequest)
		u, err := db.DefaultDb.GetUser(req.ID)
		if err != nil {
			return nil, err
		}
		addressID, cardID := req.AddressID, req.CardID
		if addressID == "" {
			if len(u.Addresses) == 0 {
				return nil, ErrNoAddressOrCard
			}
			addressID = u.Addresses[0].ID
		}
		if cardID == "" {
			if len(u.Cards) == 0 {
				return nil, ErrNoAddressOrCard
			}
			cardID = u.Cards[0].ID
		}
		a, err := db.DefaultDb.GetAddress(addressID)
		if err != nil {
			return nil, err
		}
		c, err := db.DefaultDb.GetCard(cardID)
		if err != nil {
			return nil, err
		}
		var customer interface{} = checkoutCustomer{ID: u.UserID, FirstName: u.FirstName, LastName: u.LastName, Username: u.Username}
		if req.Relleno != "" {
			customer = checkoutCustomerRelleno{customer.(checkoutCustomer), req.Relleno}
		}
		return checkoutResponse{
			Customer: customer,
			Address:  a,
			Card:     c,
		}, nil
	}
}

func decodeCheckoutRequest(_ context.Context, r *http.Request) (interface{}, error) {
	q := r.URL.Query()
	relleno := rellenoActual()
	if conProyeccion() && q.Get("campos") != "" {
		relleno = "" // S6: R4 on the aggregated read drops the unused padding
	}
	return checkoutRequest{ID: mux.Vars(r)["id"], AddressID: q.Get("addressId"), CardID: q.Get("cardId"), Relleno: relleno}, nil
}

func encodeCheckoutResponse(_ context.Context, w http.ResponseWriter, response interface{}) error {
	w.Header().Set("Content-Type", "application/json")
	return json.NewEncoder(w).Encode(response)
}
