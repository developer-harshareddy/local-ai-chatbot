

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.metrics import RequestMetrics, request_metrics
from api.security import settings as security_settings


TEST_API_KEY = "test-api-key-for-automated-tests-123456"


@pytest.fixture(autouse=True)
def reset_metrics_and_configure_api_key(monkeypatch):
    monkeypatch.setattr(
        security_settings,
        "api_key",
        TEST_API_KEY
    )

    request_metrics.reset()

    yield

    request_metrics.reset()


def test_metrics_endpoint_rejects_missing_api_key():
    with TestClient(app) as test_client:
        response = test_client.get("/api/v1/metrics")

    assert response.status_code == 401


def test_metrics_endpoint_rejects_invalid_api_key():
    with TestClient(app) as test_client:
        response = test_client.get(
            "/api/v1/metrics",
            headers={"X-API-Key": "invalid-key"}
        )

    assert response.status_code == 401


def test_metrics_endpoint_accepts_valid_api_key():
    with TestClient(app) as test_client:
        response = test_client.get(
            "/api/v1/metrics",
            headers={"X-API-Key": TEST_API_KEY}
        )

    assert response.status_code == 200

    data = response.json()

    assert data["total_requests"] == 0
    assert data["successful_requests"] == 0
    assert data["client_errors"] == 0
    assert data["server_errors"] == 0
    assert data["average_latency_ms"] == 0.0
    assert data["max_latency_ms"] == 0.0


def test_request_metrics_calculates_counts_and_latency():
    metrics = RequestMetrics()

    metrics.record(200, 100.0)
    metrics.record(404, 200.0)
    metrics.record(500, 300.0)

    result = metrics.snapshot()

    assert result["total_requests"] == 3
    assert result["successful_requests"] == 1
    assert result["client_errors"] == 1
    assert result["server_errors"] == 1
    assert result["average_latency_ms"] == 200.0
    assert result["max_latency_ms"] == 300.0


def test_metrics_count_health_requests():
    with TestClient(app) as test_client:
        response = test_client.get("/api/v1/health")

    assert response.status_code == 200

    result = request_metrics.snapshot()

    assert result["total_requests"] == 1
    assert result["successful_requests"] == 1
