
import math

import pytest

from embeddings import EmbeddingService
from chunking import chunk_pages


@pytest.fixture(scope="module")
def embedding_service():
    """Load the embedding model once for this test module."""
    return EmbeddingService()


@pytest.fixture(scope="module")
def sample_chunks():
    """Prepare sample banking document chunks."""
    sample_pages = [
        {
            "page": 1,
            "text": (
                "MiniBank supports customer registration "
                "and account management. "
            ) * 15
        },
        {
            "page": 2,
            "text": (
                "MiniBank supports transaction processing "
                "and payment operations. "
            ) * 15
        }
    ]

    return chunk_pages(
        sample_pages,
        chunk_size=200,
        overlap=40,
        source="banking_document.pdf"
    )


def test_generate_embeddings_for_chunks(
    embedding_service,
    sample_chunks
):
    chunk_texts = [item["text"] for item in sample_chunks]

    vectors = embedding_service.generate_embeddings(chunk_texts)

    assert len(vectors) == len(sample_chunks)

    for vector in vectors:
        assert isinstance(vector, list)
        assert len(vector) == 384

        # Verify that the embedding is normalized.
        magnitude = math.sqrt(sum(value ** 2 for value in vector))
        assert magnitude == pytest.approx(1.0, abs=0.001)


def test_generate_single_embedding(embedding_service):
    vector = embedding_service.generate_embedding(
        "How can I register a new customer?"
    )

    assert isinstance(vector, list)
    assert len(vector) == 384

    magnitude = math.sqrt(sum(value ** 2 for value in vector))
    assert magnitude == pytest.approx(1.0, abs=0.001)


def test_empty_text_list_returns_empty_list(embedding_service):
    assert embedding_service.generate_embeddings([]) == []


def test_empty_single_text_is_rejected(embedding_service):
    with pytest.raises(ValueError, match="Text cannot be empty"):
        embedding_service.generate_embedding("   ")


def test_empty_text_inside_batch_is_rejected(embedding_service):
    with pytest.raises(ValueError, match="All texts must be non-empty"):
        embedding_service.generate_embeddings(
            ["Valid banking text", "   "]
        )
