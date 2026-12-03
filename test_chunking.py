
from chunking import chunk_text, chunk_pages


def test_basic_text_chunking():
    sample_text = """
    MiniBank is a banking application.

    It supports customer registration,
    account management and transaction processing.

    Customers can register using their email address.
    The application validates customer information
    before saving records in PostgreSQL.
    """ * 10

    chunks = chunk_text(
        sample_text,
        chunk_size=200,
        overlap=40
    )

    assert isinstance(chunks, list)
    assert len(chunks) > 1

    for chunk in chunks:
        assert isinstance(chunk, str)
        assert chunk.strip()


def test_pdf_page_chunking():
    sample_pages = [
        {
            "page": 1,
            "text": "Customer registration and account management. " * 30
        },
        {
            "page": 2,
            "text": "Transaction processing and payment operations. " * 30
        }
    ]

    page_chunks = chunk_pages(
        sample_pages,
        chunk_size=200,
        overlap=40,
        source="banking_document.pdf"
    )

    assert isinstance(page_chunks, list)
    assert len(page_chunks) > 1

    for item in page_chunks:
        assert "id" in item
        assert "metadata" in item
        assert "text" in item

        assert item["text"].strip()
        assert item["metadata"]["source"] == "banking_document.pdf"


def test_empty_text_returns_empty_list():
    result = chunk_text("")

    assert result == []
