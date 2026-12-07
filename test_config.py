

import logging

import pytest

from config import Settings
from api.logging_config import configure_logging, JSONFormatter
import json
from datetime import datetime, timezone

def test_default_configuration(monkeypatch):

    for variable in (
        "OLLAMA_URL",
        "OLLAMA_MODEL",
        "OLLAMA_CONNECT_TIMEOUT",
        "OLLAMA_READ_TIMEOUT",
        "OLLAMA_MAX_RETRIES",
        "OLLAMA_RETRY_DELAY_SECONDS",
        "MAX_REQUEST_BODY_BYTES",
        "CORS_ALLOWED_ORIGINS"
    ):
        monkeypatch.delenv(variable, raising=False)

    settings = Settings()

    assert settings.ollama_url == (
        "http://localhost:11434/api/chat"
    )
    assert settings.model_name == "qwen2.5:1.5b"
    assert settings.connect_timeout == 10
    assert settings.read_timeout == 300
    assert settings.max_retries == 2
    assert settings.retry_delay_seconds == 2
    assert settings.max_request_body_bytes == 1048576
    assert settings.cors_allowed_origins == [
        "http://localhost:8501"
    ]

def test_environment_variables_override_defaults(monkeypatch):

    monkeypatch.setenv(
        "OLLAMA_MODEL",
        "qwen2.5:1.5b"
    )
    monkeypatch.setenv(
        "OLLAMA_MAX_RETRIES",
        "4"
    )
    monkeypatch.setenv(
        "OLLAMA_CONNECT_TIMEOUT",
        "15"
    )

    settings = Settings()

    assert settings.model_name == "qwen2.5:1.5b"
    assert settings.max_retries == 4
    assert settings.connect_timeout == 15


@pytest.mark.parametrize(
    "variable,value,error_message",
    [
        (
            "OLLAMA_URL",
            "invalid-url",
            "OLLAMA_URL must start with"
        ),
        (
            "OLLAMA_MODEL",
            "   ",
            "OLLAMA_MODEL cannot be empty"
        ),
        (
            "OLLAMA_CONNECT_TIMEOUT",
            "0",
            "OLLAMA_CONNECT_TIMEOUT must be greater than zero"
        ),
        (
            "OLLAMA_READ_TIMEOUT",
            "-1",
            "OLLAMA_READ_TIMEOUT must be greater than zero"
        ),
        (
            "OLLAMA_MAX_RETRIES",
            "-1",
            "OLLAMA_MAX_RETRIES cannot be negative"
        ),
        (
            "OLLAMA_RETRY_DELAY_SECONDS",
            "-1",
            "OLLAMA_RETRY_DELAY_SECONDS cannot be negative"
        )
    ]
)
def test_invalid_configuration(
    monkeypatch,
    variable,
    value,
    error_message
):

    monkeypatch.setenv(variable, value)

    with pytest.raises(
        ValueError,
        match=error_message
    ):
        Settings()


@pytest.mark.parametrize(
    "variable",
    [
        "OLLAMA_CONNECT_TIMEOUT",
        "OLLAMA_READ_TIMEOUT",
        "OLLAMA_MAX_RETRIES",
        "OLLAMA_RETRY_DELAY_SECONDS"
    ]
)
def test_non_numeric_configuration_is_rejected(
    monkeypatch,
    variable
):

    monkeypatch.setenv(variable, "invalid")

    with pytest.raises(ValueError):
        Settings()


def test_default_environment_is_development(monkeypatch):

    monkeypatch.delenv("APP_ENV", raising=False)

    settings = Settings()

    assert settings.app_env == "development"
    assert settings.debug is True
    assert settings.api_docs_enabled is True


def test_production_environment_disables_debug_and_docs(monkeypatch):

    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "https://example.com"
    )
    monkeypatch.setenv(
        "TRUSTED_HOSTS",
        "api.example.com"
    )

    settings = Settings()

    assert settings.app_env == "production"
    assert settings.debug is False
    assert settings.api_docs_enabled is False


def test_development_environment_enables_debug_and_docs(monkeypatch):

    monkeypatch.setenv("APP_ENV", "development")

    settings = Settings()

    assert settings.app_env == "development"
    assert settings.debug is True
    assert settings.api_docs_enabled is True


def test_invalid_application_environment_is_rejected(monkeypatch):

    monkeypatch.setenv("APP_ENV", "testing")

    with pytest.raises(
        ValueError,
        match="APP_ENV must be development or production"
    ):
        Settings()


def test_configure_logging_uses_debug_level_in_development(
    monkeypatch
):
    monkeypatch.setenv("APP_ENV", "development")

    root_logger = logging.getLogger()

    # Restore the original root logger level after this test.
    monkeypatch.setattr(root_logger, "level", root_logger.level)

    settings = Settings()

    configure_logging(settings)

    assert root_logger.level == logging.DEBUG
    assert root_logger.getEffectiveLevel() == logging.DEBUG


def test_configure_logging_uses_info_level_in_production(
    monkeypatch
):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "https://example.com"
    )
    monkeypatch.setenv(
        "TRUSTED_HOSTS",
        "api.example.com"
    )
    root_logger = logging.getLogger()

    # Restore the original root logger level after this test.
    monkeypatch.setattr(root_logger, "level", root_logger.level)

    settings = Settings()

    configure_logging(settings)

    assert root_logger.level == logging.INFO
    assert root_logger.getEffectiveLevel() == logging.INFO

def test_api_key_must_be_at_least_32_characters(monkeypatch):
    monkeypatch.setenv("API_KEY", "short-key")

    with pytest.raises(
        ValueError,
        match="API_KEY must contain at least 32 characters"
    ):
        Settings()


def test_api_key_cannot_be_empty(monkeypatch):
    monkeypatch.setenv("API_KEY", "")

    with pytest.raises(
        ValueError,
        match="API_KEY must contain at least 32 characters"
    ):
        Settings()


def test_valid_api_key_is_accepted(monkeypatch):
    test_api_key = "test-api-key-for-automated-tests-123456"
    monkeypatch.setenv("API_KEY", test_api_key)

    app_settings = Settings()

    assert app_settings.api_key == test_api_key

def test_valid_chat_rate_limit_is_accepted(monkeypatch):
    monkeypatch.setenv("CHAT_RATE_LIMIT", "20/minute")

    app_settings = Settings()

    assert app_settings.chat_rate_limit == "20/minute"


def test_zero_chat_rate_limit_is_rejected(monkeypatch):
    monkeypatch.setenv("CHAT_RATE_LIMIT", "0/minute")

    with pytest.raises(
        ValueError,
        match="CHAT_RATE_LIMIT"
    ):
        Settings()


def test_invalid_chat_rate_limit_format_is_rejected(monkeypatch):
    monkeypatch.setenv("CHAT_RATE_LIMIT", "10/month")

    with pytest.raises(
        ValueError,
        match="CHAT_RATE_LIMIT"
    ):
        Settings()


def test_custom_max_request_body_size_is_accepted(monkeypatch):
    monkeypatch.setenv(
        "MAX_REQUEST_BODY_BYTES",
        "2097152"
    )

    app_settings = Settings()

    assert app_settings.max_request_body_bytes == 2097152


@pytest.mark.parametrize(
    "value",
    [
        "0",
        "-1"
    ]
)
def test_invalid_max_request_body_size_is_rejected(
    monkeypatch,
    value
):
    monkeypatch.setenv(
        "MAX_REQUEST_BODY_BYTES",
        value
    )

    with pytest.raises(
        ValueError,
        match="MAX_REQUEST_BODY_BYTES"
    ):
        Settings()


def test_non_numeric_max_request_body_size_is_rejected(
    monkeypatch
):
    monkeypatch.setenv(
        "MAX_REQUEST_BODY_BYTES",
        "invalid"
    )

    with pytest.raises(ValueError):
        Settings()


def test_multiple_cors_origins_are_accepted(monkeypatch):
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:8501,https://example.com"
    )

    app_settings = Settings()

    assert app_settings.cors_allowed_origins == [
        "http://localhost:8501",
        "https://example.com"
    ]


def test_empty_cors_origins_are_rejected(monkeypatch):
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "")

    with pytest.raises(
        ValueError,
        match="CORS_ALLOWED_ORIGINS"
    ):
        Settings()


@pytest.mark.parametrize(
    "origin",
    [
        "*",
        "localhost:8501",
        "ftp://localhost:8501",
        "http://localhost:8501/"
    ]
)
def test_invalid_cors_origins_are_rejected(
    monkeypatch,
    origin
):
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        origin
    )

    with pytest.raises(
        ValueError,
        match="CORS"
    ):
        Settings()

def test_production_requires_explicit_cors_origins(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("CORS_ALLOWED_ORIGINS", raising=False)
    monkeypatch.setenv(
        "TRUSTED_HOSTS",
        "api.example.com"
    )

    with pytest.raises(
        ValueError,
        match="CORS_ALLOWED_ORIGINS must be explicitly configured"
    ):
        Settings()


def test_production_requires_explicit_trusted_hosts(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "https://example.com"
    )
    monkeypatch.delenv("TRUSTED_HOSTS", raising=False)

    with pytest.raises(
        ValueError,
        match="TRUSTED_HOSTS must be explicitly configured"
    ):
        Settings()


def test_production_rejects_http_cors_origins(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "http://example.com"
    )
    monkeypatch.setenv(
        "TRUSTED_HOSTS",
        "api.example.com"
    )

    with pytest.raises(
        ValueError,
        match="Production CORS origins must use HTTPS"
    ):
        Settings()


def test_production_accepts_https_cors_and_explicit_hosts(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "https://example.com,https://app.example.com"
    )
    monkeypatch.setenv(
        "TRUSTED_HOSTS",
        "api.example.com,example.com"
    )

    settings = Settings()

    assert settings.cors_allowed_origins == [
        "https://example.com",
        "https://app.example.com"
    ]
    assert settings.trusted_hosts == [
        "api.example.com",
        "example.com"
    ]
    assert settings.debug is False
    assert settings.api_docs_enabled is False


def test_json_formatter_outputs_structured_log():
    formatter = JSONFormatter()

    record = logging.LogRecord(
        name="api.main",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="Application startup complete",
        args=(),
        exc_info=None
    )

    formatted = formatter.format(record)
    log_data = json.loads(formatted)

    assert log_data["level"] == "INFO"
    assert log_data["logger"] == "api.main"
    assert log_data["message"] == "Application startup complete"

    timestamp = datetime.fromisoformat(
        log_data["timestamp"].replace("Z", "+00:00")
    )

    assert timestamp.tzinfo == timezone.utc


def test_json_formatter_includes_exception_details():
    formatter = JSONFormatter()

    try:
        raise ValueError("Test exception")
    except ValueError:
        record = logging.LogRecord(
            name="api.main",
            level=logging.ERROR,
            pathname=__file__,
            lineno=10,
            msg="An operation failed",
            args=(),
            exc_info=__import__("sys").exc_info()
        )

    formatted = formatter.format(record)
    log_data = json.loads(formatted)

    assert log_data["level"] == "ERROR"
    assert log_data["message"] == "An operation failed"
    assert "ValueError: Test exception" in log_data["exception"]
