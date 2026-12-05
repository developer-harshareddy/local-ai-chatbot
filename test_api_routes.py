

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.exceptions import SessionNotFoundError
from api.routes import chat as chat_route
from config import Settings
from api.main import create_app
from api.security import settings as security_settings
from api.rate_limiter import limiter
from api.routes import health as health_route
from unittest.mock import MagicMock

TEST_API_KEY = "test-api-key-for-automated-tests-123456"


@pytest.fixture(autouse=True)
def configure_test_api_key(monkeypatch):

    monkeypatch.setattr(
        security_settings,
        "api_key",
        TEST_API_KEY
    )

    # Clear rate-limit counters before each test.
    limiter.reset()

    yield

    # Clear rate-limit counters after each test.
    limiter.reset()

client = TestClient(
    app,
    headers={
        "X-API-Key": TEST_API_KEY
    }
)


def test_missing_session_returns_404(monkeypatch):
    def mock_process_chat(message, session_id):
        raise SessionNotFoundError(
            "Conversation session was not found."
        )

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": str(uuid4()),
            "message": "Get account details for ACC1001"
        }
    )

    assert response.status_code == 404

    assert response.json()["detail"] == (
        "Conversation session was not found."
    )


def test_unexpected_value_error_returns_500(monkeypatch):
    def mock_process_chat(message, session_id):
        raise ValueError("Unexpected processing error")

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "message": "Get account details for ACC1001"
        }
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Unable to process the chat request."
    )

    assert "Unexpected processing error" not in response.text


def test_empty_message_returns_422():
    response = client.post(
        "/api/v1/chat",
        json={
            "message": "   "
        }
    )

    assert response.status_code == 422


def test_invalid_session_id_returns_422():
    response = client.post(
        "/api/v1/chat",
        json={
            "session_id": "invalid-session",
            "message": "Hello"
        }
    )

    assert response.status_code == 422


def test_chat_message_at_max_length_is_accepted(monkeypatch):
    captured = {}

    def mock_process_chat(message, session_id):
        captured["message"] = message

        return {
            "session_id": uuid4(),
            "answer": "Message accepted.",
            "workflow_status": "completed",
            "tool_calls_count": 0
        }

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    message = "A" * 5000

    response = client.post(
        "/api/v1/chat",
        json={"message": message}
    )

    assert response.status_code == 200
    assert captured["message"] == message
    assert len(captured["message"]) == 5000


def test_chat_message_over_max_length_returns_422(monkeypatch):
    process_chat_called = False

    def mock_process_chat(message, session_id):
        nonlocal process_chat_called
        process_chat_called = True

        return {
            "session_id": uuid4(),
            "answer": "Message accepted.",
            "workflow_status": "completed",
            "tool_calls_count": 0
        }

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    message = "A" * 5001

    response = client.post(
        "/api/v1/chat",
        json={"message": message}
    )

    assert response.status_code == 422
    assert process_chat_called is False


def test_development_api_documentation_routes_are_enabled(monkeypatch):

    monkeypatch.setenv("APP_ENV", "development")

    app_settings = Settings()
    test_app = create_app(app_settings)

    with TestClient(test_app) as test_client:

        assert test_client.get("/docs").status_code == 200
        assert test_client.get("/redoc").status_code == 200
        assert test_client.get("/openapi.json").status_code == 200


def test_production_api_documentation_routes_are_disabled(monkeypatch):

    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "https://example.com"
    )
    monkeypatch.setenv(
    "TRUSTED_HOSTS",
    "api.example.com,testserver"
    )

    app_settings = Settings()
    test_app = create_app(app_settings)

    with TestClient(test_app) as test_client:

        assert test_app.debug is False

        assert test_client.get("/docs").status_code == 404
        assert test_client.get("/redoc").status_code == 404
        assert test_client.get("/openapi.json").status_code == 404


def test_user_message_is_not_written_to_api_logs(monkeypatch, caplog):
    sensitive_message = "CONFIDENTIAL_USER_MESSAGE_123"

    def mock_process_chat(message, session_id):
        return {
            "session_id": uuid4(),
            "answer": "Your account is active.",
            "workflow_status": "completed",
            "tool_calls_count": 0
        }

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    with caplog.at_level("DEBUG"):
        response = client.post(
            "/api/v1/chat",
            json={"message": sensitive_message}
        )

    assert response.status_code == 200
    assert sensitive_message not in caplog.text


def test_exception_details_are_not_written_to_api_logs(
    monkeypatch,
    caplog
):
    sensitive_error = "CONFIDENTIAL_DATABASE_PASSWORD_123"

    def mock_process_chat(message, session_id):
        raise ValueError(sensitive_error)

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    with caplog.at_level("DEBUG"):
        response = client.post(
            "/api/v1/chat",
            json={"message": "Hello"}
        )

    assert response.status_code == 500

    assert (
        response.json()["detail"]
        == "Unable to process the chat request."
    )

    assert sensitive_error not in caplog.text


def test_successful_api_logs_do_not_include_session_id(
    monkeypatch,
    caplog
):
    generated_session_id = uuid4()

    def mock_process_chat(message, session_id):
        return {
            "session_id": generated_session_id,
            "answer": "Your account is active.",
            "workflow_status": "completed",
            "tool_calls_count": 0
        }

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    with caplog.at_level("INFO"):
        response = client.post(
            "/api/v1/chat",
            json={"message": "Hello"}
        )

    assert response.status_code == 200
    assert str(generated_session_id) not in caplog.text
    assert "workflow_status=completed" in caplog.text
    assert "tool_calls_count=0" in caplog.text

def test_chat_endpoint_rejects_missing_api_key():
    unauthenticated_client = TestClient(app)

    response = unauthenticated_client.post(
        "/api/v1/chat",
        json={
            "message": "Get account details for ACC1001"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing API key."


def test_chat_endpoint_rejects_invalid_api_key():
    unauthenticated_client = TestClient(
        app,
        headers={
            "X-API-Key": "incorrect-api-key"
        }
    )

    response = unauthenticated_client.post(
        "/api/v1/chat",
        json={
            "message": "Get account details for ACC1001"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API key."


def test_health_endpoint_is_public():
    unauthenticated_client = TestClient(app)

    response = unauthenticated_client.get(
        "/api/v1/health"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "UP"


def test_readiness_endpoint_returns_ready_when_dependencies_are_up(
    monkeypatch
):
    monkeypatch.setattr(
        health_route,
        "check_database",
        lambda: "UP"
    )
    monkeypatch.setattr(
        health_route,
        "check_ollama",
        lambda: "UP"
    )

    unauthenticated_client = TestClient(app)

    response = unauthenticated_client.get("/api/v1/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "READY"
    assert response.json()["dependencies"] == {
        "database": "UP",
        "ollama": "UP"
    }


def test_readiness_endpoint_returns_503_when_database_is_down(
    monkeypatch
):
    monkeypatch.setattr(
        health_route,
        "check_database",
        lambda: "DOWN"
    )
    monkeypatch.setattr(
        health_route,
        "check_ollama",
        lambda: "UP"
    )

    response = TestClient(app).get("/api/v1/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "NOT_READY"
    assert response.json()["dependencies"]["database"] == "DOWN"


def test_readiness_endpoint_returns_503_when_ollama_is_down(
    monkeypatch
):
    monkeypatch.setattr(
        health_route,
        "check_database",
        lambda: "UP"
    )
    monkeypatch.setattr(
        health_route,
        "check_ollama",
        lambda: "DOWN"
    )

    response = TestClient(app).get("/api/v1/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "NOT_READY"
    assert response.json()["dependencies"]["ollama"] == "DOWN"


def test_readiness_endpoint_returns_503_when_all_dependencies_are_down(
    monkeypatch
):
    monkeypatch.setattr(
        health_route,
        "check_database",
        lambda: "DOWN"
    )
    monkeypatch.setattr(
        health_route,
        "check_ollama",
        lambda: "DOWN"
    )

    response = TestClient(app).get("/api/v1/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "NOT_READY"
    assert response.json()["dependencies"] == {
        "database": "DOWN",
        "ollama": "DOWN"
    }


def test_chat_endpoint_enforces_rate_limit(monkeypatch):

    def mock_process_chat(message, session_id):
        return {
            "session_id": uuid4(),
            "answer": "Your account is active.",
            "workflow_status": "completed",
            "tool_calls_count": 0
        }

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    # Send ten requests within the configured limit.
    for request_number in range(10):

        response = client.post(
            "/api/v1/chat",
            json={
                "message": f"Test request {request_number}"
            }
        )

        assert response.status_code == 200, (
            f"Request {request_number + 1} "
            f"unexpectedly returned {response.status_code}"
        )

    # The eleventh request must be rejected.
    response = client.post(
        "/api/v1/chat",
        json={
            "message": "This request should exceed the limit"
        }
    )

    assert response.status_code == 429

    assert "rate limit" in response.text.lower()


def test_oversized_request_body_returns_413(monkeypatch):
    monkeypatch.setenv(
        "MAX_REQUEST_BODY_BYTES",
        "100"
    )

    test_app = create_app(Settings())

    payload = (
        b'{"message":"'
        + b"A" * 200
        + b'"}'
    )

    with TestClient(
        test_app,
        headers={"X-API-Key": TEST_API_KEY}
    ) as test_client:

        response = test_client.post(
            "/api/v1/chat",
            content=payload,
            headers={"Content-Type": "application/json"}
        )

    assert response.status_code == 413
    assert response.json()["detail"] == "Request body too large."


def test_chunked_request_without_content_length_returns_413(
    monkeypatch
):
    monkeypatch.setenv(
        "MAX_REQUEST_BODY_BYTES",
        "100"
    )

    test_app = create_app(Settings())

    body_chunks = iter([
        b'{"message":"',
        b"A" * 100,
        b'"}'
    ])

    with TestClient(
        test_app,
        headers={"X-API-Key": TEST_API_KEY}
    ) as test_client:

        response = test_client.post(
            "/api/v1/chat",
            content=body_chunks,
            headers={"Content-Type": "application/json"}
        )

    assert response.status_code == 413
    assert response.json()["detail"] == "Request body too large."


def test_request_body_within_limit_is_accepted(monkeypatch):
    monkeypatch.setenv(
        "MAX_REQUEST_BODY_BYTES",
        "100"
    )

    def mock_process_chat(message, session_id):
        return {
            "session_id": uuid4(),
            "answer": "Request accepted.",
            "workflow_status": "completed",
            "tool_calls_count": 0
        }

    monkeypatch.setattr(
        chat_route,
        "process_chat",
        mock_process_chat
    )

    test_app = create_app(Settings())

    with TestClient(
        test_app,
        headers={"X-API-Key": TEST_API_KEY}
    ) as test_client:

        response = test_client.post(
            "/api/v1/chat",
            json={"message": "Hello"}
        )

    assert response.status_code == 200
    assert response.json()["answer"] == "Request accepted."

def test_chat_rejects_unexpected_request_fields():
    response = client.post(
        "/api/v1/chat",
        json={
            "message": "Hello",
            "unexpected_field": "not allowed"
        }
    )

    assert response.status_code == 422


def test_cors_allows_configured_origin():
    response = client.get(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:8501"
        }
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:8501"
    )


def test_cors_does_not_allow_unconfigured_origin():
    response = client.get(
        "/api/v1/health",
        headers={
            "Origin": "http://malicious-example.com"
        }
    )

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers


def test_cors_preflight_request_allows_configured_origin():
    response = client.options(
        "/api/v1/chat",
        headers={
            "Origin": "http://localhost:8501",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": (
                "content-type,x-api-key"
            )
        }
    )

    assert response.status_code == 200

    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:8501"
    )

    assert "POST" in response.headers[
        "access-control-allow-methods"
    ]

    allowed_headers = response.headers[
        "access-control-allow-headers"
    ].lower()

    assert "content-type" in allowed_headers
    assert "x-api-key" in allowed_headers


def test_security_headers_are_present_on_health_response():
    response = client.get("/api/v1/health")

    assert response.status_code == 200

    assert response.headers["x-content-type-options"] == "nosniff"

    assert response.headers["x-frame-options"] == "DENY"

    assert response.headers["referrer-policy"] == (
        "strict-origin-when-cross-origin"
    )

    assert response.headers["permissions-policy"] == (
        "camera=(), microphone=(), geolocation=()"
    )


def test_security_headers_are_present_on_readiness_response(
    monkeypatch
):
    monkeypatch.setattr(
        health_route,
        "check_database",
        lambda: "UP"
    )
    monkeypatch.setattr(
        health_route,
        "check_ollama",
        lambda: "UP"
    )

    response = client.get("/api/v1/ready")

    assert response.status_code == 200

    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"

    assert response.headers["referrer-policy"] == (
        "strict-origin-when-cross-origin"
    )

    assert response.headers["permissions-policy"] == (
        "camera=(), microphone=(), geolocation=()"
    )


def test_security_headers_are_present_on_error_response():
    unauthenticated_client = TestClient(app)

    response = unauthenticated_client.post(
        "/api/v1/chat",
        json={"message": "Hello"}
    )

    assert response.status_code == 401

    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == (
        "strict-origin-when-cross-origin"
    )
    assert response.headers["permissions-policy"] == (
        "camera=(), microphone=(), geolocation=()"
    )
def test_trusted_host_allows_configured_host():
    response = client.get(
        "/api/v1/health",
        headers={"Host": "localhost"}
    )

    assert response.status_code == 200


def test_trusted_host_rejects_unconfigured_host():
    response = client.get(
        "/api/v1/health",
        headers={"Host": "malicious.example.com"}
    )

    assert response.status_code == 400


def test_database_readiness_check_succeeds(monkeypatch):
    connection = MagicMock()
    connection.__enter__.return_value = connection

    monkeypatch.setattr(
        health_route,
        "get_connection",
        lambda: connection
    )

    result = health_route.check_database()

    assert result == "UP"
    connection.execute.assert_called_once_with("SELECT 1")


def test_database_readiness_check_handles_connection_failure(
    monkeypatch
):
    def mock_get_connection():
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        health_route,
        "get_connection",
        mock_get_connection
    )

    result = health_route.check_database()

    assert result == "DOWN"


def test_ollama_readiness_check_succeeds(monkeypatch):
    mock_response = MagicMock()

    monkeypatch.setattr(
        health_route.requests,
        "get",
        lambda url, timeout: mock_response
    )

    result = health_route.check_ollama()

    assert result == "UP"
    mock_response.raise_for_status.assert_called_once()


def test_ollama_readiness_check_handles_connection_failure(
    monkeypatch
):
    def mock_get(url, timeout):
        raise health_route.requests.ConnectionError(
            "Ollama unavailable"
        )

    monkeypatch.setattr(
        health_route.requests,
        "get",
        mock_get
    )

    result = health_route.check_ollama()

    assert result == "DOWN"

def test_application_lifespan_logs_startup_and_shutdown(caplog):

    test_app = create_app(Settings())

    with caplog.at_level("INFO"):

        with TestClient(test_app):
            assert "Application startup complete" in caplog.text

        assert "Application shutdown complete" in caplog.text


def test_api_v1_routes_are_registered():

    openapi_schema = app.openapi()

    paths = openapi_schema["paths"]

    assert "/api/v1/health" in paths
    assert "/api/v1/ready" in paths
    assert "/api/v1/chat" in paths

    assert "get" in paths["/api/v1/health"]
    assert "get" in paths["/api/v1/ready"]
    assert "post" in paths["/api/v1/chat"]