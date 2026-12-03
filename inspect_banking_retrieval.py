
from agent.fintech_agent import get_banking_rag_service


question = "What is a savings account?"

rag_service = get_banking_rag_service()

results = rag_service.retrieve_context(
    question,
    top_k=5
)

print("\n========== CHUNK ORDER INSPECTION ==========")

for index, result in enumerate(results, start=1):

    metadata = result.get("metadata", {})

    print(f"\nRESULT {index}")
    print("Topic:", metadata.get("topic"))
    print("Chunk index:", metadata.get("chunk_index"))
    print("Source:", metadata.get("source"))
    print("Text length:", len(result.get("text", "")))
    print("Distance:", result.get("distance"))

    print("\nContent:")
    print(result.get("text"))

