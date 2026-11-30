from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

VECTOR_DB_PATH = PROJECT_ROOT / "vector_db"

COLLECTION_NAME = "sql_knowledge"

MODEL_NAME = "all-MiniLM-L6-v2"

DEFAULT_TOP_K = 5


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================


print("\nLoading embedding model...")

embedding_model = SentenceTransformer(MODEL_NAME)

print("[SUCCESS] Embedding model loaded")


# ==========================================
# CONNECT TO CHROMADB
# ==========================================

print("\nConnecting to ChromaDB...")

if not VECTOR_DB_PATH.exists():
    raise FileNotFoundError(
        f"Vector database not found: {VECTOR_DB_PATH}"
    )

client = chromadb.PersistentClient(
    path=str(VECTOR_DB_PATH)
)

try:
    collection = client.get_collection(
        name=COLLECTION_NAME
    )

except Exception as error:
    raise RuntimeError(
        f"Collection '{COLLECTION_NAME}' not found. "
        "Run vector_store.py first."
    ) from error


print("[SUCCESS] Connected to ChromaDB")
print("Collection:", COLLECTION_NAME)
print("Stored chunks:", collection.count())


# ==========================================
# RETRIEVE RELEVANT KNOWLEDGE
# ==========================================

def retrieve_context(question, top_k=DEFAULT_TOP_K):

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    total_chunks = collection.count()

    if total_chunks == 0:
        print("[WARNING] ChromaDB collection is empty.")
        return []

    top_k = min(top_k, total_chunks)

    # Generate embedding for the user's question
    query_embedding = embedding_model.encode(
        question,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=top_k,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved_chunks = []

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for index, content in enumerate(documents):

        retrieved_chunks.append({
            "content": content,
            "metadata": metadatas[index],
            "distance": distances[index]
        })

    return retrieved_chunks


# ==========================================
# TEST RETRIEVER
# ==========================================

if __name__ == "__main__":

    test_questions = [
        "What is the difference between INNER JOIN and LEFT JOIN?",
        "How can I retrieve data from a database using SELECT?",
        "What is the difference between WHERE CLAUSE AND HAVING CLAUSE?"
    ]

    for question in test_questions:

        print("\n" + "=" * 60)
        print("QUESTION:", question)
        print("=" * 60)

        results = retrieve_context(
            question=question,
            top_k=5
        )

        if not results:
            print("No relevant information found.")
            continue

        for index, result in enumerate(results, start=1):

            metadata = result["metadata"]

            print(f"\nRESULT {index}")
            print("-" * 40)

            print("Document:", metadata.get("filename"))
            print("Page:", metadata.get("page"))
            print("Distance:", round(result["distance"], 4))

            print("\nContent:")
            print(result["content"][:500])

    print("\nRETRIEVER TEST COMPLETED")