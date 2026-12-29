import unittest

from evaluate import LARGE, POLICIES, score
from router import load, route


def req(task="extract", lang="en", tokens="900", conf="0.90"):
    return {"task": task, "lang": lang, "tokens": tokens, "small_conf": conf}


class RouterTest(unittest.TestCase):
    def test_trusted_segment_uses_small(self):
        self.assertEqual(route(req()).model, "small")

    def test_confident_hindi_extract_still_goes_straight_to_large(self):
        self.assertEqual(route(req(lang="hi", conf="0.99"))[:2], ("large", False))

    def test_length_limit(self):
        self.assertEqual(route(req(tokens="2800")).model, "small")
        self.assertEqual(route(req(tokens="2801"))[:2], ("large", False))

    def test_low_confidence_falls_back_and_records_both_calls(self):
        self.assertEqual(route(req(conf="0.74"))[:2], ("large", True))

    def test_unknown_task_or_language_goes_to_large(self):
        self.assertEqual(route(req(task="translate")).model, "large")
        self.assertEqual(route(req(lang="ta")).model, "large")

    def test_missing_confidence_is_accepted(self):
        self.assertEqual(route(req(conf="")).model, "small")

    def test_every_policy_accepts_missing_confidence(self):
        row = {**req(conf=""), "small_ok": "1", "large_ok": "1"}
        for name, policy in POLICIES.items():
            with self.subTest(name):
                self.assertEqual(score([row], policy)[0], 1)

    def test_fallback_is_charged_for_both_models(self):
        row = {**req(tokens="2000", conf="0.5"), "small_ok": "0", "large_ok": "1"}
        correct, cost, latency = score([row], route)
        self.assertEqual(correct, 1)
        self.assertAlmostEqual(cost, 2000 * (0.20 + 3.00) / 1e6)
        self.assertAlmostEqual(latency, 2.4)

    def test_labels_do_not_affect_decisions(self):
        for row in load("data.csv"):
            unlabelled = {k: v for k, v in row.items() if not k.endswith("_ok")}
            self.assertEqual(route(row), route(unlabelled))

    def test_always_large_matches_hand_calculation(self):
        correct, cost, _ = score(load("data.csv"), lambda r: LARGE)
        self.assertEqual(correct, 22)
        self.assertAlmostEqual(cost, 28950 * 3 / 1e6)


if __name__ == "__main__":
    unittest.main()
