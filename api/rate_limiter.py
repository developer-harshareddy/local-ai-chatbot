

import hashlib

from slowapi import Limiter
from slowapi.util import get_remote_address

from config import settings


def get_rate_limit_key(request):
    """
    Generate a rate-limit key for an authenticated API client.

    Hash the API key so the original credential is not retained
    as the limiter's client identifier.
    """

    api_key = request.headers.get("X-API-Key")

    if api_key:
        return hashlib.sha256(
            api_key.encode("utf-8")
        ).hexdigest()

    # Fallback for requests without an API key.
    return get_remote_address(request)


limiter = Limiter(
    key_func=get_rate_limit_key,
    default_limits=[],
    storage_uri="memory://"
)
