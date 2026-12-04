

from uuid import UUID
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):
    """
    Request schema for the FinTech AI chat API.
    """

    session_id: UUID | None = None

    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="User's message to the FinTech AI assistant."
    )

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


class ChatResponse(BaseModel):
    """
    Response schema for the FinTech AI chat API.
    """

    session_id: UUID

    answer: str

    workflow_status: Literal[
        "started",
        "processing",
        "tool_executed",
        "completed",
        "error"
    ]

    tool_calls_count: int = Field(
        ge=0
    )


class HealthResponse(BaseModel):
    """
    Response schema for backend health checks.
    """

    application: str

    status: Literal["UP", "DOWN"]

    message: str


class ChatMessageResponse(BaseModel):
    """
    Individual conversation message.
    """

    role: Literal["user", "assistant"]

    content: str


class ChatHistoryResponse(BaseModel):
    """
    Conversation history response.
    """

    session_id: UUID

    messages: list[ChatMessageResponse]


class SessionResponse(BaseModel):
    """
    Conversation session information.
    """

    id: UUID

    created_at: str | None = None

    message_count: int = Field(
        ge=0
    )


class SessionListResponse(BaseModel):
    """
    List of available conversation sessions.
    """

    sessions: list[SessionResponse]
