
import os
from uuid import uuid4
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing. Check your .env file.")

def get_connection():
    """Create a PostgreSQL connection."""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)

def create_session():
    """Create and return a new conversation UUID."""
    session_id = uuid4()
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO chat_sessions (id) VALUES (%s)",
            (session_id,)
        )
    return str(session_id)

def save_message(session_id, role, content):
    """Persist one user or assistant message."""
    if role not in ("user", "assistant"):
        raise ValueError("Only user and assistant messages can be saved.")
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO chat_messages (session_id, role, content)
               VALUES (%s, %s, %s)""",
            (session_id, role, content)
        )

def get_messages(session_id):
    """Return messages in chronological order for the LLM."""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT role, content
               FROM chat_messages
               WHERE session_id = %s
               ORDER BY id ASC""",
            (session_id,)
        ).fetchall()
    return [{"role": row["role"], "content": row["content"]} for row in rows]

def list_sessions():
    """Return saved sessions with friendly titles and combined message counts."""

    query = """
        SELECT
            s.id,
            s.created_at,

            (
                SELECT COUNT(*)
                FROM chat_messages cm
                WHERE cm.session_id = s.id
            )
            +
            (
                SELECT COUNT(*)
                FROM agent_chat_messages am
                WHERE am.session_id = s.id
            ) AS message_count,

            COALESCE(
                (
                    SELECT messages.content
                    FROM (
                        SELECT content, created_at, id
                        FROM chat_messages
                        WHERE session_id = s.id
                          AND role = 'user'

                        UNION ALL

                        SELECT content, created_at, id
                        FROM agent_chat_messages
                        WHERE session_id = s.id
                          AND role = 'user'
                    ) AS messages
                    ORDER BY created_at ASC, id ASC
                    LIMIT 1
                ),
                'New conversation'
            ) AS title

        FROM chat_sessions s
        ORDER BY s.created_at DESC
    """

    with get_connection() as conn:
        return conn.execute(query).fetchall()


def delete_session(session_id):
    """Delete a session; its messages are removed by ON DELETE CASCADE."""
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM chat_sessions WHERE id = %s",
            (session_id,)
        )


def save_agent_message(session_id, role, content):
    """Persist one LangGraph agent conversation message."""

    if role not in ("user", "assistant"):
        raise ValueError(
            "Only user and assistant messages can be saved."
        )

    if not isinstance(content, str) or not content.strip():
        raise ValueError(
            "Message content must be a non-empty string."
        )

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO agent_chat_messages
                (session_id, role, content)
            VALUES (%s, %s, %s)
            """,
            (session_id, role, content)
        )


def get_agent_messages(session_id):
    """Retrieve LangGraph agent history in chronological order."""

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT role, content
            FROM agent_chat_messages
            WHERE session_id = %s
            ORDER BY id ASC
            """,
            (session_id,)
        ).fetchall()

    return [
        {
            "role": row["role"],
            "content": row["content"]
        }
        for row in rows
    ]
