
import logging
import time

import requests
from requests.exceptions import ConnectionError

from config import settings


logger = logging.getLogger(__name__)


OLLAMA_URL = settings.ollama_url

CONNECT_TIMEOUT = settings.connect_timeout
READ_TIMEOUT = settings.read_timeout

MAX_RETRIES = settings.max_retries
RETRY_DELAY_SECONDS = settings.retry_delay_seconds

RETRYABLE_STATUS_CODES = {502, 503, 504}


def post_ollama(payload, stream=False):
    """
    Send a request to Ollama.

    Retry only connection failures and temporary server errors.
    Do not automatically retry timeouts or other HTTP errors.
    """

    for attempt in range(MAX_RETRIES + 1):

        try:

            response = requests.post(
                OLLAMA_URL,
                json=payload,
                stream=stream,
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT)
            )

            if response.status_code in RETRYABLE_STATUS_CODES:

                if attempt < MAX_RETRIES:

                    logger.warning(
                        "Temporary Ollama HTTP error | "
                        "status=%s | retry=%s",
                        response.status_code,
                        attempt + 1
                    )

                    response.close()
                    time.sleep(RETRY_DELAY_SECONDS)
                    continue

            response.raise_for_status()

            return response

        except ConnectionError:

            if attempt >= MAX_RETRIES:
                raise

            logger.warning(
                "Ollama connection failed | retry=%s",
                attempt + 1
            )

            time.sleep(RETRY_DELAY_SECONDS)

    raise RuntimeError("Ollama request failed after retries.")
