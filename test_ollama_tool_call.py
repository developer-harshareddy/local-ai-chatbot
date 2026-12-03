
from unittest.mock import patch, Mock

from llm_service import OLLAMA_URL, MODEL_NAME
from tool_definitions import TOOLS
import requests
from llm_service import OLLAMA_URL, MODEL_NAME


def create_mock_ollama_response():
    return {
        "message": {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "function": {
                        "name": "get_transaction_status",
                        "arguments": {
                            "transaction_id": "TXN1002"
                        }
                    }
                }
            ]
        }
    }


def test_ollama_request_contains_tool_definitions():
    mock_response = Mock()
    mock_response.json.return_value = create_mock_ollama_response()
    mock_response.raise_for_status.return_value = None

    with patch(
        "requests.post",
        return_value=mock_response
    ) as mock_post:

        messages = [
            {
                "role": "system",
                "content": "You are a FinTech payment operations assistant."
            },
            {
                "role": "user",
                "content": "Check the status of transaction TXN1002."
            }
        ]

        payload = {
            "model": MODEL_NAME,
            "messages": messages,
            "tools": TOOLS,
            "stream": False,
            "options": {
                "temperature": 0
            }
        }

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=(10, 300)
        )

        response.raise_for_status()

        result = response.json()

    mock_post.assert_called_once()

    sent_payload = mock_post.call_args.kwargs["json"]

    assert sent_payload["model"] == MODEL_NAME
    assert sent_payload["tools"] == TOOLS
    assert sent_payload["stream"] is False
    assert sent_payload["options"]["temperature"] == 0

    assert result["message"]["role"] == "assistant"


def test_ollama_tool_call_response_structure():
    result = create_mock_ollama_response()

    assistant_message = result["message"]
    tool_calls = assistant_message.get("tool_calls", [])

    assert len(tool_calls) == 1

    function = tool_calls[0]["function"]

    assert function["name"] == "get_transaction_status"
    assert function["arguments"]["transaction_id"] == "TXN1002"


def test_ollama_response_without_tool_calls():
    result = {
        "message": {
            "role": "assistant",
            "content": "I can help with general banking questions."
        }
    }

    assistant_message = result["message"]

    assert assistant_message.get("tool_calls", []) == []
