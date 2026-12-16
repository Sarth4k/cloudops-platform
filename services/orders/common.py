import os, time
from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

REQUESTS = Counter("http_requests_total", "Requests", ["service", "status"])
LATENCY = Histogram("http_request_seconds", "Latency", ["service"])


def add_observability(app: FastAPI, name: str):
    @app.middleware("http")
    async def measure(request: Request, call_next):
        start = time.time()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            if request.url.path not in ("/metrics", "/healthz", "/readyz"):
                REQUESTS.labels(name, str(status)).inc()
                LATENCY.labels(name).observe(time.time() - start)

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
