

import os

from dotenv import load_dotenv


# Load environment variables from the project .env file.
load_dotenv()


class Settings:
    """Centralized application configuration."""

    def __init__(self):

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
