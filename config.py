
import os
import re
from dotenv import load_dotenv


# Load environment variables from the project .env file.
load_dotenv()


class Settings:
    """Centralized application configuration."""

    def __init__(self):

        # Application environment.
        self.app_env = os.getenv(
            "APP_ENV",
            "development"
        ).strip().lower()

        # API authentication.
        self.api_key = os.getenv(
            "API_KEY",
            ""
        ).strip()
        # API rate limiting.
        self.chat_rate_limit = os.getenv(
            "CHAT_RATE_LIMIT",
            "10/minute"
        ).strip()
        # API request body size limit (1 MiB by default).
        self.max_request_body_bytes = int(
            os.getenv(
                "MAX_REQUEST_BODY_BYTES",
                "1048576"
            )
        )
        # Environment-dependent settings.
        self.debug = self.app_env == "development"

        self.api_docs_enabled = (
            self.app_env != "production"
        )

        # Ollama configuration.
        self.ollama_url = os.getenv(
            "OLLAMA_URL",
            "http://localhost:11434/api/chat"
        )

        self.model_name = os.getenv(
            "OLLAMA_MODEL",
            "qwen2.5:1.5b"
        )

        self.connect_timeout = int(
            os.getenv("OLLAMA_CONNECT_TIMEOUT", "10")
        )

        self.read_timeout = int(
            os.getenv("OLLAMA_READ_TIMEOUT", "300")
        )

        self.max_retries = int(
            os.getenv("OLLAMA_MAX_RETRIES", "2")
        )

        self.retry_delay_seconds = int(
            os.getenv("OLLAMA_RETRY_DELAY_SECONDS", "2")
        )

        self.validate()

    def validate(self):
        """Validate application configuration."""

        if self.app_env not in (
            "development",
            "production"
        ):
            raise ValueError(
                "APP_ENV must be development or production."
            )

        if len(self.api_key) < 32:
            raise ValueError(
                "API_KEY must contain at least 32 characters."
            )
        rate_limit_match = re.fullmatch(
            r"(\d+)/(second|minute|hour|day)",
            self.chat_rate_limit
        )

        if (
            rate_limit_match is None
            or int(rate_limit_match.group(1)) <= 0
        ):
            raise ValueError(
                "CHAT_RATE_LIMIT must use a positive request count "
                "and a supported period, such as 10/minute."
            )
        if self.max_request_body_bytes <= 0:
            raise ValueError(
                "MAX_REQUEST_BODY_BYTES must be greater than zero."
            )
        if not self.ollama_url.startswith(
            ("http://", "https://")
        ):
            raise ValueError(
                "OLLAMA_URL must start with http:// or https://."
            )

        if not self.model_name.strip():
            raise ValueError(
                "OLLAMA_MODEL cannot be empty."
            )

        if self.connect_timeout <= 0:
            raise ValueError(
                "OLLAMA_CONNECT_TIMEOUT must be greater than zero."
            )

        if self.read_timeout <= 0:
            raise ValueError(
                "OLLAMA_READ_TIMEOUT must be greater than zero."
            )

        if self.max_retries < 0:
            raise ValueError(
                "OLLAMA_MAX_RETRIES cannot be negative."
            )

        if self.retry_delay_seconds < 0:
            raise ValueError(
                "OLLAMA_RETRY_DELAY_SECONDS cannot be negative."
            )


settings = Settings()
