# Architecture: LLM Evaluation and Observability Platform

```mermaid
flowchart TD
 D[Labeled cases] --> E[Metric engine]
 R[Response runs] --> E
 E --> A[Aggregate metrics]
 A --> G[Regression gate]
 A --> M[Metrics endpoint]
 G --> C[CI outcome]
```

- Exact match and token F1 compare supplied answers with references; citation precision checks supplied IDs. They do not establish semantic correctness or hallucination rate.
- p95 uses nearest-rank percentile; costs use explicit client-provided prices, not current vendor pricing.
- Compare runs using `POST /compare` with matching case IDs and an F1 regression tolerance. No fake benchmark is included.
- `/metrics` exposes in-memory Prometheus-text counters for evaluation requests and evaluated cases. It resets on restart.
- Extension: RAGAS/LLM-judge metric adapters, OpenTelemetry traces, durable experiment store, model runners and calibrated human labels.

## Trust and deployment boundary

The sample system is a local reference implementation, not a hardened multi-tenant service. Bind to localhost; before exposing it, add authentication, rate limits, persistent storage as appropriate, monitoring and review of privacy/security requirements. Never use real customer data in the included fixtures. Test with representative data before making performance claims.

## Verification

Run `python -m unittest discover -s tests -v`. Tests exercise deterministic behavior on synthetic inputs; no model-quality or production-throughput claim is implied.
