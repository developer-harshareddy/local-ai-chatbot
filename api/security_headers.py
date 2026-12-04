

class SecurityHeadersMiddleware:
    """
    Add security-related HTTP response headers.
    """

    SECURITY_HEADERS = [
        (
            b"x-content-type-options",
            b"nosniff"
        ),
        (
            b"x-frame-options",
            b"DENY"
        ),
        (
            b"referrer-policy",
            b"strict-origin-when-cross-origin"
        ),
        (
            b"permissions-policy",
            b"camera=(), microphone=(), geolocation=()"
        )
    ]

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_security_headers(message):

            if message["type"] == "http.response.start":

                headers = list(
                    message.get("headers", [])
                )

                existing_names = {
                    name.lower()
                    for name, value in headers
                }

                for name, value in self.SECURITY_HEADERS:

                    if name not in existing_names:
                        headers.append((name, value))

                message = {
                    **message,
                    "headers": headers
                }

            await send(message)

        await self.app(
            scope,
            receive,
            send_with_security_headers
        )
