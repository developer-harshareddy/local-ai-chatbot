

import pytest

from config import Settings


def test_default_configuration(monkeypatch):

    for variable in (
        "OLLAMA_URL",
        "OLLAMA_MODEL",
        "OLLAMA_CONNECT_TIMEOUT",
        "OLLAMA_READ_TIMEOUT",
        "OLLAMA_MAX_RETRIES",
        "OLLAMA_RETRY_DELAY_SECONDS"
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
