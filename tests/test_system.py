import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.core import *

client = TestClient(app)


class EvaluationTests(unittest.TestCase):
    def test_f1(self):
        self.assertAlmostEqual(f1("a b", "a"), 2 / 3)

    def test_endpoint(self):
        case = {
            "id": "q",
            "reference": "90 days",
            "answer": "90 days",
            "latency_ms": 12,
            "input_tokens": 100,
        }
        res = client.post(
            "/evaluate", json={"cases": [case], "input_cost_per_million": 2}
        ).json()
        self.assertEqual(res["mean_f1"], 1)
        self.assertEqual(res["p95_latency_ms"], 12)
        self.assertAlmostEqual(res["estimated_cost"], 0.0002)
        self.assertIn("evaluation_cases_total", client.get("/metrics").text)

    def test_regression(self):
        a = {"id": "q", "reference": "yes", "answer": "yes"}
        b = {**a, "answer": "no"}
        self.assertFalse(compare([a], [b])["passed"])

    def test_mismatch(self):
        with self.assertRaises(ValueError):
            compare([{"id": "a", "reference": "x"}], [{"id": "b", "reference": "x"}])
