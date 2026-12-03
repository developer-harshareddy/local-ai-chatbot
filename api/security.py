
import secrets

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from config import settings


API_KEY_HEADER = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def verify_api_key(
    api_key: str | None = Security(API_KEY_HEADER)
):
    """
    Validate the API key supplied in the request header.
    """

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key.",
            headers={"WWW-Authenticate": "ApiKey"}
        )

    if not secrets.compare_digest(
        api_key,
        settings.api_key
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key.",
            headers={"WWW-Authenticate": "ApiKey"}
        )

    return True