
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

        # CORS configuration.
        default_cors_origins = (
            "http://localhost:8501"
            if self.app_env == "development"
            else ""
        )

        self.cors_allowed_origins = [
            origin.strip()
            for origin in os.getenv(
                "CORS_ALLOWED_ORIGINS",
                default_cors_origins
            ).split(",")
            if origin.strip()
        ]
        # Trusted host configuration.
        default_trusted_hosts = (
            "localhost,127.0.0.1,testserver"
            if self.app_env == "development"
            else ""
        )

        self.trusted_hosts = [
            host.strip()
            for host in os.getenv(
                "TRUSTED_HOSTS",
                default_trusted_hosts
            ).split(",")
            if host.strip()
        ]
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
        # Production must explicitly configure CORS and trusted hosts.
        if self.app_env == "production":

            if not os.getenv("CORS_ALLOWED_ORIGINS", "").strip():
                raise ValueError(
                    "CORS_ALLOWED_ORIGINS must be explicitly "
                    "configured in production."
                )

            if not os.getenv("TRUSTED_HOSTS", "").strip():
                raise ValueError(
                    "TRUSTED_HOSTS must be explicitly "
                    "configured in production."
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

        if not self.cors_allowed_origins:
            raise ValueError(
                "CORS_ALLOWED_ORIGINS must contain "
                "at least one allowed origin."
            )

        for origin in self.cors_allowed_origins:

            if origin == "*":
                raise ValueError(
                    "Wildcard CORS origins are not allowed."
                )

            if not origin.startswith(
                ("http://", "https://")
            ):
                raise ValueError(
                    "Each CORS origin must start with "
                    "http:// or https://."
                )

            if origin.endswith("/"):
                raise ValueError(
                    "CORS origins must not end with a slash."
                )

        if not self.trusted_hosts:
            raise ValueError(
                "TRUSTED_HOSTS must contain "
                "at least one allowed host."
            )

        for host in self.trusted_hosts:
            if host == "*":
                raise ValueError(
                    "Wildcard trusted hosts are not allowed."
                )
        if self.app_env == "production":
            if any(
                origin.startswith("http://")
                for origin in self.cors_allowed_origins
            ):
                raise ValueError(
                    "Production CORS origins must use HTTPS."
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
