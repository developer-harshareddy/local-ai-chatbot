
from unittest.mock import Mock

from rag_service import RAGService


def create_sample_results():
    return [
        {
            "text": "Customers can transfer money using NEFT, IMPS or RTGS.",
            "metadata": {
                "source": "banking_guide.pdf",
                "page": 2
            },
            "distance": 0.15
        },
        {
            "text": "IMPS supports instant fund transfers.",
            "metadata": {
                "source": "payment_guide.pdf",
                "page": 4
            },
            "distance": 0.25
        }
    ]


def create_rag_service(results=None):
    embedding_service = Mock()
    embedding_service.generate_embedding.return_value = [
        0.1, 0.2, 0.3
    ]

    vector_store = Mock()
    vector_store.search.return_value = (
        results if results is not None else create_sample_results()
    )

    rag_service = RAGService(
        embedding_service=embedding_service,
        vector_store=vector_store
    )

    return rag_service, embedding_service, vector_store


def test_retrieve_context_generates_embedding_and_searches():
    rag_service, embedding_service, vector_store = (
        create_rag_service()
    )

    results = rag_service.retrieve_context(
        "  How can a customer transfer money?  ",
        top_k=3
    )

    embedding_service.generate_embedding.assert_called_once_with(
        "How can a customer transfer money?"
    )

    vector_store.search.assert_called_once_with(
        [0.1, 0.2, 0.3],
        top_k=3
    )

    assert len(results) == 2
    assert results[0]["metadata"]["source"] == "banking_guide.pdf"


def test_empty_question_does_not_generate_embedding():
    rag_service, embedding_service, vector_store = (
        create_rag_service()
    )

    assert rag_service.retrieve_context("") == []
    assert rag_service.retrieve_context("   ") == []

    embedding_service.generate_embedding.assert_not_called()
    vector_store.search.assert_not_called()


def test_build_context_includes_document_metadata_and_content():
    rag_service, _, _ = create_rag_service()

    context = rag_service.build_context(create_sample_results())

    assert "banking_guide.pdf" in context
    assert "Page: 2" in context
    assert "NEFT, IMPS or RTGS" in context
    assert "payment_guide.pdf" in context
    assert "Page: 4" in context


def test_build_context_handles_empty_results():
    rag_service, _, _ = create_rag_service()

    context = rag_service.build_context([])

    assert context == (
        "No relevant information was found in the knowledge base."
    )


def test_build_context_handles_missing_metadata():
    rag_service, _, _ = create_rag_service()

    results = [
        {
            "text": "Some banking information."
        }
    ]

    context = rag_service.build_context(results)

    assert "Unknown source" in context
    assert "Not applicable" in context
    assert "Some banking information." in context


def test_build_rag_messages_contains_context_and_question():
    rag_service, _, _ = create_rag_service()

    question = "How can a customer transfer money?"

    messages = rag_service.build_rag_messages(
        question=question,
        results=create_sample_results()
    )

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"

    assert "document-grounded ai assistant" in (
    messages[0]["content"].lower()
    )

    assert "banking_guide.pdf" in messages[1]["content"]
    assert "NEFT, IMPS or RTGS" in messages[1]["content"]
    assert question in messages[1]["content"]


def test_build_rag_messages_handles_empty_results():
    rag_service, _, _ = create_rag_service()

    messages = rag_service.build_rag_messages(
        question="How can a customer transfer money?",
        results=[]
    )

    assert "No relevant information was found" in (
        messages[1]["content"]
    )

    assert "Do not invent facts" in messages[0]["content"]
    assert "untrusted data" in messages[0]["content"]
