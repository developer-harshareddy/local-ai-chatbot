
from unittest.mock import Mock, patch

import pytest

from requests.exceptions import (
    ConnectionError,
    HTTPError,
    Timeout
)

from ollama_client import post_ollama


def make_response(status_code=200):
    response = Mock()
    response.status_code = status_code
    response.raise_for_status.return_value = None
    response.close.return_value = None
    return response


def test_successful_request():
    response = make_response()

    with patch(
        "ollama_client.requests.post",
        return_value=response
    ) as mock_post:

        result = post_ollama({"model": "test-model"})

    assert result is response
    assert mock_post.call_count == 1


def test_connection_error_retries_and_succeeds():

    response = make_response()

    with patch(
        "ollama_client.requests.post",
        side_effect=[
            ConnectionError(),
            ConnectionError(),
            response
        ]
    ) as mock_post, patch("ollama_client.time.sleep"):

        result = post_ollama({"model": "test-model"})

    assert result is response
    assert mock_post.call_count == 3


def test_connection_error_after_max_retries():

    with patch(
        "ollama_client.requests.post",
        side_effect=ConnectionError()
    ) as mock_post, patch("ollama_client.time.sleep"):

        with pytest.raises(ConnectionError):
            post_ollama({"model": "test-model"})

    assert mock_post.call_count == 3


def test_http_503_retries_and_succeeds():

    response = make_response()

    with patch(
        "ollama_client.requests.post",
        side_effect=[
            make_response(503),
            make_response(503),
            response
        ]
    ) as mock_post, patch("ollama_client.time.sleep"):

        result = post_ollama({"model": "test-model"})

    assert result is response
    assert mock_post.call_count == 3


def test_http_400_does_not_retry():

    response = make_response(400)
    response.raise_for_status.side_effect = HTTPError(
        "400 Bad Request"
    )

    with patch(
        "ollama_client.requests.post",
        return_value=response
    ) as mock_post:

        with pytest.raises(HTTPError):
            post_ollama({"model": "test-model"})

    assert mock_post.call_count == 1


def test_timeout_does_not_retry():

    with patch(
        "ollama_client.requests.post",
        side_effect=Timeout()
    ) as mock_post:

        with pytest.raises(Timeout):
            post_ollama({"model": "test-model"})

    assert mock_post.call_count == 1


def test_stream_parameter_is_forwarded():

    response = make_response()

    with patch(
        "ollama_client.requests.post",
        return_value=response
    ) as mock_post:

        post_ollama(
            {"model": "test-model"},
            stream=True
        )

    assert mock_post.call_args.kwargs["stream"] is True


print("Ollama client retry tests loaded successfully.")