from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from .core import evaluate, compare
from .security import configure_security

app = FastAPI(title="LLM Evaluation", version="0.2.0")

configure_security(app, body_limit=1000000)


@app.get("/health")
def health():
    return {"status": "ok"}


from fastapi.responses import PlainTextResponse
from threading import Lock


class Case(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=100)
    reference: str = Field(max_length=20000)
    answer: str = Field(max_length=20000)
    expected_citations: list[str] = Field(default_factory=list, max_length=100)
    citations: list[str] = Field(default_factory=list, max_length=100)
    latency_ms: float | None = Field(
        default=None, ge=0, le=86_400_000, allow_inf_nan=False
    )
    input_tokens: int = Field(default=0, ge=0, le=10_000_000)
    output_tokens: int = Field(default=0, ge=0, le=10_000_000)


class Run(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cases: list[Case] = Field(min_length=1, max_length=1000)
    input_cost_per_million: float = Field(
        default=0, ge=0, le=1_000_000, allow_inf_nan=False
    )
    output_cost_per_million: float = Field(
        default=0, ge=0, le=1_000_000, allow_inf_nan=False
    )


class Comparison(BaseModel):
    model_config = ConfigDict(extra="forbid")
    baseline: list[Case] = Field(min_length=1, max_length=1000)
    candidate: list[Case] = Field(min_length=1, max_length=1000)
    tolerance: float = Field(default=0.05, ge=0, le=1)


counters = {"requests": 0, "cases": 0}
lock = Lock()


@app.post("/evaluate")
def run(req: Run):
    try:
        result = evaluate(
            [c.model_dump() for c in req.cases],
            req.input_cost_per_million,
            req.output_cost_per_million,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    with lock:
        counters["requests"] += 1
        counters["cases"] += len(req.cases)
    return result


@app.post("/compare")
def regression(req: Comparison):
    try:
        return compare(
            [c.model_dump() for c in req.baseline],
            [c.model_dump() for c in req.candidate],
            req.tolerance,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    with lock:
        return f"# TYPE evaluation_requests_total counter\nevaluation_requests_total {counters['requests']}\n# TYPE evaluation_cases_total counter\nevaluation_cases_total {counters['cases']}\n"
