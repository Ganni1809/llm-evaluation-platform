# LLM Evaluation and Observability Platform

Reproducible offline response evaluation with lexical F1, exact match, citation precision, latency percentiles, token-cost calculation from supplied rates, and regression gates.

> Local reference implementation using synthetic data and deterministic components. Production deployment requires additional controls and validation.

## Architecture

```mermaid
flowchart TD
 D[Labeled cases] --> E[Metric engine]
 R[Response runs] --> E
 E --> A[Aggregate metrics]
 A --> G[Regression gate]
 A --> M[Metrics endpoint]
 G --> C[CI outcome]
```

See [architecture notes](docs/architecture.md) for design choices, limitations and extension points.

## Quick start

Requires Python 3.11 or 3.12.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for interactive API documentation. All sample inputs are synthetic.

### Example

POST `/evaluate` with this JSON using Swagger UI:

```json
{
  "cases": [
    {
      "id": "q1",
      "reference": "90 days",
      "answer": "90 days",
      "expected_citations": [
        "p1"
      ],
      "citations": [
        "p1"
      ],
      "latency_ms": 120,
      "input_tokens": 100,
      "output_tokens": 20
    }
  ],
  "input_cost_per_million": 0.5,
  "output_cost_per_million": 1.0
}
```

### Docker

```bash
docker compose up --build
```

Open http://127.0.0.1:8000/docs. Stop with `docker compose down`.

## Engineering notes

- Exact match and token F1 compare supplied answers with references; citation precision checks supplied IDs. They do not establish semantic correctness or hallucination rate.
- p95 uses nearest-rank percentile; costs use explicit client-provided prices, not current vendor pricing.
- Compare runs using `POST /compare` with matching case IDs and an F1 regression tolerance. No fake benchmark is included.
- `/metrics` exposes in-memory Prometheus-text counters for evaluation requests and evaluated cases. It resets on restart.
- Extension: RAGAS/LLM-judge metric adapters, OpenTelemetry traces, durable experiment store, model runners and calibrated human labels.

## Repository layout

- `app/`: application and service logic
- `data/`: synthetic fixtures
- `tests/`: unit and API tests
- `docs/`: architecture and limitations
- `.github/workflows/ci.yml`: test workflow
- `Dockerfile`, `compose.yaml`: reproducible container entry point

No API keys are required for the default mode. Do not commit real secrets, private documents or production telemetry.


## Security and deployment

See [SECURITY.md](SECURITY.md) before running outside localhost. Request size, schema validation and response headers are enforced by the application. Set `PORTFOLIO_API_TOKEN` for authenticated API access (send `Authorization: Bearer <token>`), and `PORTFOLIO_ANALYST_TOKEN` for privileged actions (send via `X-Portfolio-Analyst-Token`). Use distinct random values of at least 32 characters. Do not expose the local demo to untrusted networks. Docker Compose uses reduced privileges and resource limits.
