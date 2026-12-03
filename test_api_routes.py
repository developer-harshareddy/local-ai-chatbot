

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.exceptions import SessionNotFoundError
from api.routes import chat as chat_route


client = TestClient(app)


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
