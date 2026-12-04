

class RequestSizeLimitMiddleware:
    """
    Enforce a maximum HTTP request body size.

    Checks Content-Length when available and also counts
    actual received bytes to protect chunked requests.
    """

    def __init__(self, app, max_request_body_bytes):
        self.app = app
        self.max_request_body_bytes = max_request_body_bytes

    async def __call__(self, scope, receive, send):

        # Only process HTTP requests.
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        content_length_values = [
            value
            for name, value in scope.get("headers", [])
            if name.lower() == b"content-length"
            ]

        if len(content_length_values) > 1:
            await self._reject_bad_request(send)
            return

        content_length = (
            content_length_values[0]
            if content_length_values
            else None
        )

        # Reject oversized requests immediately when possible.
        if content_length is not None:

            if not content_length.isdigit():
                await self._reject_bad_request(send)
                return

            declared_size = int(content_length)

            if declared_size > self.max_request_body_bytes:
                await self._reject_request(send)
                return

        # Buffer and count the actual request body.
        body_messages = []
        total_size = 0

        while True:
            message = await receive()

            if message["type"] == "http.disconnect":
                break

            if message["type"] != "http.request":
                continue

            body = message.get("body", b"")
            total_size += len(body)

            if total_size > self.max_request_body_bytes:
                await self._reject_request(send)
                return

            body_messages.append(message)

            if not message.get("more_body", False):
                break

        # Replay the validated body to the application.
        message_index = 0

        async def receive_with_body():
            nonlocal message_index

            if message_index < len(body_messages):
                message = body_messages[message_index]
                message_index += 1
                return message

            return await receive()

        await self.app(
            scope,
            receive_with_body,
            send
        )

    async def _reject_bad_request(self, send):

        body = b'{"detail":"Invalid Content-Length header."}'

        await send({
            "type": "http.response.start",
            "status": 400,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode("ascii"))
            ]
        })

        await send({
            "type": "http.response.body",
            "body": body
        })

    async def _reject_request(self, send):

        body = b'{"detail":"Request body too large."}'

        await send({
            "type": "http.response.start",
            "status": 413,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode("ascii"))
            ]
        })

        await send({
            "type": "http.response.body",
            "body": body
        })
