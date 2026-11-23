import unittest

if __package__:
    from .registro_front import edges_from_front_log
else:
    from registro_front import edges_from_front_log


LOG = """
POST to carts: http://carts/carts/57a98d98e4b00679b4a830b2/items body: {"itemId":"abc","unitPrice":18}
GET Request to: http://user/customers/57a98d98e4b00679b4a830b2/addresses
GET Request to: http://user/customers/57a98d98e4b00679b4a830b2/cards
Posting Order: {"customer":"http://user/customers/57a98d98e4b00679b4a830b2","address":"http://user/addresses/1","card":"http://user/cards/1","items":"http://carts/carts/57a98d98e4b00679b4a830b2/items"}
noise without a url
"""


class FrontLogTests(unittest.TestCase):
    def test_known_lines_become_edges_from_front_end(self):
        edges = edges_from_front_log(LOG)
        by_target = {edge["target"]: edge for edge in edges}
        self.assertEqual(by_target["carts"]["source"], "front-end")
        self.assertEqual(by_target["carts"]["calls"], 1)
        self.assertEqual(by_target["user"]["calls"], 2)
        self.assertEqual(by_target["orders"]["calls"], 1)

    def test_bytes_are_not_invented(self):
        edges = edges_from_front_log(LOG)
        self.assertTrue(all(edge["bytes"] is None for edge in edges))

    def test_incoming_access_log_is_not_an_outbound_edge(self):
        edges = edges_from_front_log("GET /catalogue 200 3.831 ms - -\n")
        self.assertEqual(edges, [])

    def test_database_host_is_dropped(self):
        edges = edges_from_front_log("GET Request to: http://catalogue-db:3306/x\n")
        self.assertEqual(edges, [])


class FrontIdentityTests(unittest.TestCase):
    def test_https_lines_are_read(self):
        edges = edges_from_front_log("POST to carts: https://carts/carts/1/items\nGET Request to: https://user/cards\n")
        self.assertEqual([(e["target"], e["calls"]) for e in edges], [("carts", 1), ("user", 1)])

    def test_a_literal_ip_host_is_not_a_service(self):
        self.assertEqual(edges_from_front_log("GET Request to: http://10.96.0.12/catalogue\n"), [])


class FrontProtocolTests(unittest.TestCase):
    def test_the_url_scheme_is_the_reported_protocol(self):
        edges = {e["target"]: e for e in edges_from_front_log(LOG)}
        self.assertEqual(edges["user"]["protocolos"], ["http"])
        self.assertEqual(edges["orders"]["protocolos"], [])


if __name__ == "__main__":
    unittest.main()
