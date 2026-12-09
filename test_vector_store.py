
from unittest.mock import Mock, patch

import pytest

from vector_store import VectorStore


def create_vector_store():
    with patch("vector_store.chromadb.PersistentClient") as mock_client_class:

        mock_client = Mock()
        mock_collection = Mock()

        mock_client.get_or_create_collection.return_value = (
            mock_collection
        )

        mock_client_class.return_value = mock_client

        vector_store = VectorStore(
            persist_directory="test_chroma_db",
            collection_name="test_documents"
        )

    return (
        vector_store,
        mock_client_class,
        mock_client,
        mock_collection
    )


def create_sample_chunks():
    return [
        {
            "id": "chunk_1",
            "text": "Customers can register using email.",
            "metadata": {
                "source": "banking.pdf",
                "page": 1
            }
        },
        {
            "id": "chunk_2",
            "text": "Customers can transfer money.",
            "metadata": {
                "source": "banking.pdf",
                "page": 2
            }
        }
    ]


def test_vector_store_initialization():
    (
        vector_store,
        mock_client_class,
        mock_client,
        mock_collection
    ) = create_vector_store()

    mock_client_class.assert_called_once_with(
        path="test_chroma_db"
    )

    mock_client.get_or_create_collection.assert_called_once_with(
        name="test_documents",
        metadata={"hnsw:space": "cosine"}
    )

    assert vector_store.collection is mock_collection
    assert vector_store.persist_directory == "test_chroma_db"


def test_upsert_chunks_stores_documents_embeddings_and_metadata():
    vector_store, _, _, mock_collection = create_vector_store()

    chunks = create_sample_chunks()

    embeddings = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]

    vector_store.upsert_chunks(chunks, embeddings)

    mock_collection.upsert.assert_called_once_with(
        ids=["chunk_1", "chunk_2"],
        documents=[
            "Customers can register using email.",
            "Customers can transfer money."
        ],
        embeddings=embeddings,
        metadatas=[
            {"source": "banking.pdf", "page": 1},
            {"source": "banking.pdf", "page": 2}
        ]
    )


def test_upsert_chunks_rejects_mismatched_lengths():
    vector_store, _, _, mock_collection = create_vector_store()

    chunks = create_sample_chunks()
    embeddings = [[0.1, 0.2, 0.3]]

    with pytest.raises(
        ValueError,
        match="Number of chunks and embeddings must match"
    ):
        vector_store.upsert_chunks(chunks, embeddings)

    mock_collection.upsert.assert_not_called()


def test_upsert_chunks_handles_empty_input():
    vector_store, _, _, mock_collection = create_vector_store()

    vector_store.upsert_chunks([], [])

    mock_collection.upsert.assert_not_called()


def test_search_rejects_empty_query_embedding():
    vector_store, _, _, mock_collection = create_vector_store()

    with pytest.raises(
        ValueError,
        match="Query embedding cannot be empty"
    ):
        vector_store.search([], top_k=3)

    mock_collection.count.assert_not_called()


@pytest.mark.parametrize("top_k", [0, -1])
def test_search_rejects_invalid_top_k(top_k):
    vector_store, _, _, mock_collection = create_vector_store()

    with pytest.raises(
        ValueError,
        match="top_k must be greater than zero"
    ):
        vector_store.search([0.1, 0.2], top_k=top_k)

    mock_collection.count.assert_not_called()


def test_search_returns_empty_when_collection_has_no_chunks():
    vector_store, _, _, mock_collection = create_vector_store()

    mock_collection.count.return_value = 0

    results = vector_store.search(
        [0.1, 0.2, 0.3],
        top_k=3
    )

    assert results == []
    mock_collection.query.assert_not_called()


def test_search_returns_formatted_results():
    vector_store, _, _, mock_collection = create_vector_store()

    mock_collection.count.return_value = 2

    mock_collection.query.return_value = {
        "ids": [
            ["chunk_2", "chunk_1"]
        ],
        "documents": [
            [
                "Customers can transfer money.",
                "Customers can register using email."
            ]
        ],
        "metadatas": [
            [
                {"source": "banking.pdf", "page": 2},
                {"source": "banking.pdf", "page": 1}
            ]
        ],
        "distances": [
            [0.12, 0.35]
        ]
    }

    results = vector_store.search(
        [0.1, 0.2, 0.3],
        top_k=3
    )

    mock_collection.query.assert_called_once_with(
        query_embeddings=[[0.1, 0.2, 0.3]],
        n_results=2,
        include=["documents", "metadatas", "distances"]
    )

    assert len(results) == 2

    assert results[0] == {
        "id": "chunk_2",
        "text": "Customers can transfer money.",
        "metadata": {
            "source": "banking.pdf",
            "page": 2
        },
        "distance": 0.12
    }

    assert results[1]["id"] == "chunk_1"


def test_search_handles_empty_query_results():
    vector_store, _, _, mock_collection = create_vector_store()

    mock_collection.count.return_value = 2

    mock_collection.query.return_value = {
        "ids": [[]],
        "documents": [[]],
        "metadatas": [[]],
        "distances": [[]]
    }

    results = vector_store.search(
        [0.1, 0.2, 0.3],
        top_k=3
    )

    assert results == []


def test_get_total_chunks_returns_collection_count():
    vector_store, _, _, mock_collection = create_vector_store()

    mock_collection.count.return_value = 15

    total = vector_store.get_total_chunks()

    assert total == 15
    mock_collection.count.assert_called_once()


def test_list_documents_groups_chunks_by_document():
    vector_store, _, _, mock_collection = create_vector_store()

    mock_collection.get.return_value = {
        "metadatas": [
            {
                "document_id": "doc_001",
                "source": "banking.pdf"
            },
            {
                "document_id": "doc_001",
                "source": "banking.pdf"
            },
            {
                "document_id": "doc_002",
                "source": "guide.pdf"
            }
        ]
    }

    documents = vector_store.list_documents()

    assert len(documents) == 2

    assert documents[0] == {
        "document_id": "doc_001",
        "filename": "banking.pdf",
        "chunk_count": 2
    }

    assert documents[1] == {
        "document_id": "doc_002",
        "filename": "guide.pdf",
        "chunk_count": 1
    }


def test_document_exists_returns_true_for_existing_document():
    vector_store, _, _, mock_collection = create_vector_store()

    mock_collection.get.return_value = {
        "ids": ["chunk_001"]
    }

    assert vector_store.document_exists("doc_001") is True

    mock_collection.get.assert_called_once_with(
        where={"document_id": "doc_001"},
        include=["metadatas"],
        limit=1
    )


@pytest.mark.parametrize("document_id", ["unknown_doc", "", None])
def test_document_exists_returns_false_for_missing_document(
    document_id
):
    vector_store, _, _, mock_collection = create_vector_store()

    if document_id:
        mock_collection.get.return_value = {"ids": []}

    assert vector_store.document_exists(document_id) is False

    if not document_id:
        mock_collection.get.assert_not_called()
