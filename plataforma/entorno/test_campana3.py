import unittest

if __package__:
    from . import campana3
    from .campana2 import plan_blocks
else:
    import campana3
    from campana2 import plan_blocks

REF = {"orders": "tesis-orders-ref:0.4.7", "user": "tesis-user-ref:0.4.7"}
R2N = {"orders": "tesis-orders-r2n:0.4.7", "user": "tesis-user-r2n:0.4.7"}


class ArmTests(unittest.TestCase):
    def test_arm_is_read_from_the_running_images(self):
        self.assertEqual(campana3.arm_of_images(REF), "A")
        self.assertEqual(campana3.arm_of_images(R2N), "B")

    def test_a_mixed_pair_of_images_is_rejected(self):
        with self.assertRaises(RuntimeError):
            campana3.arm_of_images({"orders": REF["orders"], "user": R2N["user"]})

    def test_assignment_follows_the_swap(self):
        before = campana3.assignment({"ss-a": REF, "ss-b": R2N})
        after = campana3.assignment({"ss-a": R2N, "ss-b": REF})
        self.assertEqual(before, {"A": "ss-a", "B": "ss-b"})
        self.assertEqual(after, {"A": "ss-b", "B": "ss-a"})
        self.assertEqual(campana3.phase_of(before), "inicial")
        self.assertEqual(campana3.phase_of(after), "intercambio")

    def test_both_copies_on_the_same_arm_is_rejected(self):
        with self.assertRaises(RuntimeError):
            campana3.assignment({"ss-a": REF, "ss-b": REF})


class PlanHalfTests(unittest.TestCase):
    def test_halves_partition_the_single_seeded_draw(self):
        full = plan_blocks([10, 20], 10, 20261110)
        first = campana3.plan_half([10, 20], 10, 20261110, 1, 5)
        second = campana3.plan_half([10, 20], 10, 20261110, 6, 10)
        self.assertEqual(first + second, full)
        self.assertEqual({r["block"] for r in first}, set(range(1, 6)))
        self.assertEqual(len(first), 5 * 2 * 4)


class EquivalenceVerdictTests(unittest.TestCase):
    chosen = {"address": {"street": "Calle 2"}, "card": {"longNum": "4111111111111003"}}
    first = {"address": {"street": "Calle 1"}, "card": {"longNum": "4111111111111001"}}

    def test_the_chosen_address_and_card_pass(self):
        stored = {"address": {"street": "Calle 2"}, "card": {"longNum": "4111111111111003"}}
        verdict = campana3.equivalence_verdict(self.chosen, self.first, stored)
        self.assertTrue(verdict["ok"])

    def test_the_first_address_or_card_fails(self):
        stored = {"address": {"street": "Calle 1"}, "card": {"longNum": "4111111111111003"}}
        verdict = campana3.equivalence_verdict(self.chosen, self.first, stored)
        self.assertFalse(verdict["ok"])
        self.assertFalse(verdict["checks"]["address_is_chosen"])
        self.assertFalse(verdict["checks"]["address_is_not_first"])
        self.assertTrue(verdict["checks"]["card_is_chosen"])


if __name__ == "__main__":
    unittest.main()
