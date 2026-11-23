package works.weave.socks.orders.values;

import works.weave.socks.orders.entities.Address;
import works.weave.socks.orders.entities.Card;
import works.weave.socks.orders.entities.Customer;

public class Checkout {
    private Customer customer;
    private Address address;
    private Card card;

    public Checkout() {
    }

    public Customer getCustomer() {
        return customer;
    }

    public Address getAddress() {
        return address;
    }

    public Card getCard() {
        return card;
    }
}
