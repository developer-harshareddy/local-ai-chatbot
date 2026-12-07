

import threading
import time

from fastapi import APIRouter, Security

from api.security import verify_api_key

router = APIRouter(prefix="/api/v1", tags=["Metrics"])


class RequestMetrics:
    """Thread-safe in-memory HTTP request metrics."""

    def __init__(self):
        self._lock = threading.Lock()
        self.reset()

    def reset(self):
        with self._lock:
            self.total_requests = 0
            self.successful_requests = 0
            self.client_errors = 0
            self.server_errors = 0
            self.total_latency_ms = 0.0
            self.max_latency_ms = 0.0

    def record(self, status_code: int, latency_ms: float):
        with self._lock:
            self.total_requests += 1
            self.total_latency_ms += latency_ms
            self.max_latency_ms = max(
                self.max_latency_ms,
                latency_ms
            )

            if 200 <= status_code < 400:
                self.successful_requests += 1
            elif 400 <= status_code < 500:
                self.client_errors += 1
            elif status_code >= 500:
                self.server_errors += 1

    def snapshot(self):
        with self._lock:
            total = self.total_requests

            return {
                "total_requests": total,
                "successful_requests": self.successful_requests,
                "client_errors": self.client_errors,
                "server_errors": self.server_errors,
                "average_latency_ms": round(
                    self.total_latency_ms / total, 2
                ) if total else 0.0,
                "max_latency_ms": round(
                    self.max_latency_ms, 2
                )
            }


request_metrics = RequestMetrics()


class MetricsMiddleware:
    """Measure HTTP request counts and response latency."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        start_time = time.perf_counter()
        status_code = 500

        async def send_wrapper(message):
            nonlocal status_code

            if message["type"] == "http.response.start":
                status_code = message["status"]

            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            latency_ms = (
                time.perf_counter() - start_time
            ) * 1000

            request_metrics.record(
                status_code,
                latency_ms
            )


@router.get("/metrics")
def get_metrics(
    authenticated: bool = Security(verify_api_key)
):
    """Return application performance metrics."""

    return request_metrics.snapshot()
