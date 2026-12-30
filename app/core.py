from collections import Counter
import math
import re


def words(s):
    return re.findall(r"\w+", s.lower())


def f1(reference, answer):
    a, b = Counter(words(reference)), Counter(words(answer))
    if not a and not b:
        return 1.0
    n = sum((a & b).values())
    return 2 * n / (sum(a.values()) + sum(b.values())) if n else 0.0


def evaluate(cases, input_rate=0, output_rate=0):
    if not cases or len({x["id"] for x in cases}) != len(cases):
        raise ValueError("Require unique, nonempty cases")
    rows = []
    for c in cases:
        actual = set(c.get("citations", []))
        expected = set(c.get("expected_citations", []))
        if not expected:
            cp = None
        else:
            cp = len(actual & expected) / len(actual) if actual else 0.0
        rows.append(
            {
                "id": c["id"],
                "f1": f1(c["reference"], c["answer"]),
                "exact_match": int(words(c["reference"]) == words(c["answer"])),
                "citation_precision": cp,
            }
        )
    valid = [
        x["citation_precision"] for x in rows if x["citation_precision"] is not None
    ]
    lat = sorted(c["latency_ms"] for c in cases if c.get("latency_ms") is not None)
    return {
        "cases": rows,
        "mean_f1": sum(x["f1"] for x in rows) / len(rows),
        "exact_match_rate": sum(x["exact_match"] for x in rows) / len(rows),
        "mean_citation_precision": sum(valid) / len(valid) if valid else None,
        "p95_latency_ms": lat[math.ceil(0.95 * len(lat)) - 1] if lat else None,
        "estimated_cost": sum(
            c.get("input_tokens", 0) * input_rate
            + c.get("output_tokens", 0) * output_rate
            for c in cases
        )
        / 1_000_000,
    }


def compare(baseline, candidate, tolerance=0.05):
    if {x["id"]: x["reference"] for x in baseline} != {
        x["id"]: x["reference"] for x in candidate
    }:
        raise ValueError("Runs must use identical case IDs and references")
    delta = evaluate(candidate)["mean_f1"] - evaluate(baseline)["mean_f1"]
    return {"f1_delta": delta, "passed": delta >= -tolerance, "tolerance": tolerance}
