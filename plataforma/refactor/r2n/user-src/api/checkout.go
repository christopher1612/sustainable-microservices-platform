package api

// checkout.go adds the native R2 read to the user service (thesis, Campaign 3).
//
// GET /customers/{id}/checkout?addressId=...&cardId=...
//
// One request returns the customer, the requested address and the requested card,
// read from MongoDB through the service's own session (db.DefaultDb). There is no
// HTTP hop: the three documents are fetched by id, the same three finds that the
// original orders service triggers with its three separate HTTP reads. Without
// addressId or cardId, the first address or card of the customer is used.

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
}

type checkoutCustomer struct {
	ID        string `json:"id"`
	FirstName string `json:"firstName"`
	LastName  string `json:"lastName"`
	Username  string `json:"username"`
}

type checkoutResponse struct {
	Customer checkoutCustomer `json:"customer"`
	Address  users.Address    `json:"address"`
	Card     users.Card       `json:"card"`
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
		return checkoutResponse{
			Customer: checkoutCustomer{ID: u.UserID, FirstName: u.FirstName, LastName: u.LastName, Username: u.Username},
			Address:  a,
			Card:     c,
		}, nil
	}
}

func decodeCheckoutRequest(_ context.Context, r *http.Request) (interface{}, error) {
	q := r.URL.Query()
	return checkoutRequest{ID: mux.Vars(r)["id"], AddressID: q.Get("addressId"), CardID: q.Get("cardId")}, nil
}

func encodeCheckoutResponse(_ context.Context, w http.ResponseWriter, response interface{}) error {
	w.Header().Set("Content-Type", "application/json")
	return json.NewEncoder(w).Encode(response)
}
