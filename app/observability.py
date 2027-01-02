"""Metrics, structured logs and request tracing."""

import json
import logging
import time

from fastapi import Response
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUESTS = Counter("http_requests_total", "HTTP requests", ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Response time", ["method", "path"])

logger = logging.getLogger("task-api")
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler())

# FastAPI creates the spans itself; this only prints them to the console.
provider = TracerProvider()
exporter = ConsoleSpanExporter(formatter=lambda span: span.to_json(indent=None) + "\n")
provider.add_span_processor(SimpleSpanProcessor(exporter))
trace.set_tracer_provider(provider)


def record_request(request, status, duration, error):
    route = request.scope.get("route")
    path = route.path if route else "unmatched"
    REQUESTS.labels(request.method, path, status).inc()
    LATENCY.labels(request.method, path).observe(duration)
    level = logging.ERROR if status >= 500 else logging.INFO
    trace_id = trace.get_current_span().get_span_context().trace_id
    entry = {
        "level": logging.getLevelName(level),
        "method": request.method,
        "path": request.url.path,
        "status": status,
        "duration_ms": round(duration * 1000, 2),
        "trace_id": format(trace_id, "032x"),
        "error": error,
    }
    logger.log(level, json.dumps(entry))


async def observe_requests(request, call_next):
    start = time.perf_counter()
    status = 500
    error = None
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    except Exception as exception:
        error = repr(exception)
        raise
    finally:
        record_request(request, status, time.perf_counter() - start, error)


def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


def add_observability(app):
    app.middleware("http")(observe_requests)
    app.add_api_route("/metrics", metrics)
