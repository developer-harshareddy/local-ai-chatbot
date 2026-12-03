
import json

from config import settings
from ollama_client import OLLAMA_URL, post_ollama


MODEL_NAME = settings.model_name


def stream_llm_response(messages):
    """
    Stream responses from the local Ollama model.
    """

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": True
    }

    with post_ollama(payload, stream=True) as response:

        for line in response.iter_lines():

            if not line:
                continue

            chunk = json.loads(line.decode("utf-8"))

            content = chunk.get(
                "message", {}
            ).get("content", "")

            if content:
                yield content

            if chunk.get("done"):
                break
