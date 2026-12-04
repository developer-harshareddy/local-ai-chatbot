

import asyncio

from api.request_size_limit import RequestSizeLimitMiddleware


def test_invalid_content_length_returns_400():
    async def run_test():
        app_called = False
        sent_messages = []

        async def mock_app(scope, receive, send):
            nonlocal app_called
            app_called = True

        async def mock_receive():
            return {
                "type": "http.request",
                "body": b"",
                "more_body": False
            }

        async def mock_send(message):
            sent_messages.append(message)

        middleware = RequestSizeLimitMiddleware(
            mock_app,
            max_request_body_bytes=1024
        )

        scope = {
            "type": "http",
            "method": "POST",
            "path": "/api/v1/chat",
            "headers": [
                (b"content-length", b"invalid")
            ]
        }

        await middleware(
            scope,
            mock_receive,
            mock_send
        )

        assert app_called is False
        assert sent_messages[0]["status"] == 400
        assert (
            b"Invalid Content-Length header."
            in sent_messages[1]["body"]
        )

    asyncio.run(run_test())

def test_duplicate_content_length_returns_400():
    async def run_test():
        app_called = False
        sent_messages = []

        async def mock_app(scope, receive, send):
            nonlocal app_called
            app_called = True

        async def mock_receive():
            return {
                "type": "http.request",
                "body": b"",
                "more_body": False
            }

        async def mock_send(message):
            sent_messages.append(message)

        middleware = RequestSizeLimitMiddleware(
            mock_app,
            max_request_body_bytes=1024
        )

        scope = {
            "type": "http",
            "method": "POST",
            "path": "/api/v1/chat",
            "headers": [
                (b"content-length", b"10"),
                (b"content-length", b"20")
            ]
        }

        await middleware(scope, mock_receive, mock_send)

        assert app_called is False
        assert sent_messages[0]["status"] == 400
        assert (
            b"Invalid Content-Length header."
            in sent_messages[1]["body"]
        )

    asyncio.run(run_test())