
import re
from pathlib import Path

from chunking import chunk_text
from embeddings import EmbeddingService
from vector_store import VectorStore


BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_FILE = (
    BASE_DIR / "knowledge" / "banking_basics.txt"
)

CHROMA_DIRECTORY = BASE_DIR / "chroma_db"
COLLECTION_NAME = "banking_knowledge"


def ingest_banking_knowledge():

    print("\n========== BANKING KNOWLEDGE INGESTION ==========")

    if not KNOWLEDGE_FILE.exists():
        raise FileNotFoundError(
            f"Knowledge file not found: {KNOWLEDGE_FILE}"
        )

    text = KNOWLEDGE_FILE.read_text(encoding="utf-8")

    print("Knowledge file loaded successfully.")

    # Split the file into individual TOPIC sections.
    matches = list(
        re.finditer(r"(?m)^TOPIC:\s*(.+)$", text)
    )

    if not matches:
        raise ValueError("No TOPIC sections found.")

    chunks = []

    for topic_index, match in enumerate(matches):

        topic_name = match.group(1).strip()

        start = match.start()

        if topic_index + 1 < len(matches):
            end = matches[topic_index + 1].start()
        else:
            end = len(text)

        topic_content = text[start:end].strip()

        # Create a safe topic identifier.
        topic_slug = re.sub(
            r"[^a-z0-9]+",
            "_",
            topic_name.lower()
        ).strip("_")

        topic_chunks = chunk_text(
            topic_content,
            chunk_size=1000,
            overlap=100
            )

        for chunk_index, content in enumerate(
            topic_chunks,
            start=1
        ):

            chunks.append({
                "id": (
                    f"banking-{topic_slug}-"
                    f"{chunk_index:04d}"
                ),
                "text": content,
                "metadata": {
                    "source": KNOWLEDGE_FILE.name,
                    "topic": topic_slug,
                    "knowledge_type": "trusted_banking_knowledge",
                    "chunk_index": chunk_index
                }
            })

    print("Total topic sections:", len(matches))
    print("Total chunks generated:", len(chunks))

    # Generate embeddings.
    embedding_service = EmbeddingService()

    texts = [
        item["text"] for item in chunks
    ]

    embeddings = embedding_service.generate_embeddings(texts)

    print("Total embeddings generated:", len(embeddings))

    # Initialize the dedicated collection.
    vector_store = VectorStore(
        persist_directory=str(CHROMA_DIRECTORY),
        collection_name=COLLECTION_NAME
    )

    # Remove only the old curated banking knowledge records.
    # PDF document records are not affected.
    vector_store.collection.delete(
        where={
            "knowledge_type": "trusted_banking_knowledge"
        }
    )

    # Store the newly generated chunks.
    vector_store.upsert_chunks(
        chunks,
        embeddings
    )

    print(
        "Total chunks stored:",
        vector_store.get_total_chunks()
    )

    print("\nBanking knowledge ingestion completed successfully.")


if __name__ == "__main__":
    ingest_banking_knowledge()
