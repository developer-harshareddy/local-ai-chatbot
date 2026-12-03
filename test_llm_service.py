
import json
from unittest.mock import Mock, patch

from llm_service import stream_llm_response


def make_stream_response(chunks):
    response = Mock()

    response.__enter__ = Mock(return_value=response)
    response.__exit__ = Mock(return_value=False)

    response.iter_lines.return_value = [
        json.dumps(chunk).encode("utf-8")
        for chunk in chunks
    ]

    return response


def test_stream_llm_response_yields_text_in_order():

    response = make_stream_response([
        {"message": {"content": "Hello "}, "done": False},
        {"message": {"content": "from Ollama"}, "done": False},
        {"message": {"content": ""}, "done": True}
    ])

    with patch(
        "llm_service.post_ollama",
        return_value=response
    ) as mock_post:

        result = list(
            stream_llm_response([
                {"role": "user", "content": "Say hello"}
            ])
        )

    assert result == ["Hello ", "from Ollama"]

    mock_post.assert_called_once()

    assert mock_post.call_args.kwargs["stream"] is True


def test_stream_llm_response_stops_when_done():

    response = make_stream_response([
        {"message": {"content": "First"}, "done": False},
        {"message": {"content": "Second"}, "done": True},
        {"message": {"content": "Should not appear"}, "done": False}
    ])

    with patch(
        "llm_service.post_ollama",
        return_value=response
    ):

        result = list(
            stream_llm_response([
                {"role": "user", "content": "Test"}
            ])
        )

    assert result == ["First", "Second"]


def test_stream_llm_response_closes_response():

    response = make_stream_response([
        {"message": {"content": "Hello"}, "done": True}
    ])

    with patch(
        "llm_service.post_ollama",
        return_value=response
    ):

        list(
            stream_llm_response([
                {"role": "user", "content": "Test"}
            ])
        )

    response.__exit__.assert_called_once()


def test_stream_llm_response_handles_empty_chunks():

    response = make_stream_response([
        {"message": {"content": ""}, "done": False},
        {"message": {"content": "Working"}, "done": False},
        {"message": {"content": ""}, "done": True}
    ])

    with patch(
        "llm_service.post_ollama",
        return_value=response
    ):

        result = list(
            stream_llm_response([
                {"role": "user", "content": "Test"}
            ])
        )

    assert result == ["Working"]


print("LLM streaming tests loaded successfully.")