
from uuid import uuid4

import pytest
from pydantic import ValidationError

from api.schemas import (
    ChatRequest,
    ChatResponse,
    ChatHistoryResponse
)


def test_valid_chat_request():
    request = ChatRequest(
        message="  Get account details for ACC1001  "
    )

    assert request.message == "Get account details for ACC1001"
    assert request.session_id is None


def test_chat_request_with_session_id():
    session_id = uuid4()

    request = ChatRequest(
        session_id=session_id,
        message="Check transaction status of TXN1002"
    )

    assert request.session_id == session_id


def test_empty_chat_message_rejected():
    with pytest.raises(ValidationError):
        ChatRequest(message="   ")


def test_invalid_session_id_rejected():
    with pytest.raises(ValidationError):
        ChatRequest(
            session_id="invalid-session",
            message="Hello"
        )


def test_valid_chat_response():
    session_id = uuid4()

    response = ChatResponse(
        session_id=session_id,
        answer="Account details retrieved.",
        workflow_status="completed",
        tool_calls_count=1
    )

    assert response.workflow_status == "completed"
    assert response.session_id == session_id


def test_invalid_workflow_status_rejected():
    with pytest.raises(ValidationError):
        ChatResponse(
            session_id=uuid4(),
            answer="Test",
            workflow_status="unknown",
            tool_calls_count=0
        )

def test_message_exceeding_maximum_length_rejected():
    with pytest.raises(ValidationError):
        ChatRequest(
            message="A" * 5001
        )


def test_message_at_maximum_length_accepted():
    request = ChatRequest(
        message="A" * 5000
    )

    assert len(request.message) == 5000


def test_message_with_internal_whitespace_preserved():
    request = ChatRequest(
        message="Show account details for ACC1001"
    )

    assert request.message == "Show account details for ACC1001"