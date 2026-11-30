import sys
from pathlib import Path

import chromadb

# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

VECTOR_DB_PATH = PROJECT_ROOT / "vector_db"

COLLECTION_NAME = "sql_knowledge"


# ==========================================
# INITIALIZE CHROMADB
# ==========================================

print("\nInitializing ChromaDB...")

VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(
    path=str(VECTOR_DB_PATH)
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={
        "description": "SQL knowledge base for SQL AI Agent"
    }
)

print("[SUCCESS] ChromaDB initialized")
print("Database path:", VECTOR_DB_PATH)
print("Collection:", COLLECTION_NAME)


# ==========================================
# STORE DOCUMENT CHUNKS
# ==========================================

def store_embeddings(chunks, embeddings):

    if not chunks:
        print("[WARNING] No chunks to store")
        return

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match"
        )

    ids = []
    documents = []
    metadatas = []

    for chunk in chunks:

        ids.append(chunk["chunk_id"])

        documents.append(chunk["content"])

        metadatas.append({
            "filename": chunk["filename"],
            "file_path": chunk["file_path"],
            "page": (
                chunk["page"]
                if chunk["page"] is not None
                else -1
            )
        })

    print("\nStoring embeddings in ChromaDB...")

    # Process in batches
    batch_size = 100

    for start in range(0, len(chunks), batch_size):

        end = start + batch_size

        collection.upsert(
            ids=ids[start:end],
            documents=documents[start:end],
            embeddings=embeddings[start:end].tolist(),
            metadatas=metadatas[start:end]
        )

        print(
            f"[SUCCESS] Stored records: "
            f"{min(end, len(chunks))}/{len(chunks)}"
        )

    print("\n[SUCCESS] Embeddings stored successfully")


# ==========================================
# VERIFY STORED DATA
# ==========================================

def verify_storage():

    total_records = collection.count()

    print("\n================================")
    print("CHROMADB STORAGE VERIFICATION")
    print("================================")

    print("Collection:", COLLECTION_NAME)

    print("Total stored chunks:", total_records)

    if total_records > 0:

        result = collection.get(
            limit=1,
            include=["documents", "metadatas"]
        )

        print("\nSample stored document:")
        print(result["documents"][0])

        print("\nSample metadata:")
        print(result["metadatas"][0])

    print("\n================================")

    return total_records


# ==========================================
# TEST SEMANTIC SEARCH
# ==========================================

def search_knowledge(query_embedding, top_k=3):

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    print("\n================================")
    print("SEMANTIC SEARCH RESULTS")
    print("================================")

    for index, document in enumerate(results["documents"][0]):

        print(f"\nResult {index + 1}")

        print("Content:")
        print(document[:500])

        print("Metadata:")
        print(results["metadatas"][0][index])

        print("Distance:")
        print(results["distances"][0][index])

    return results


# ==========================================
# MAIN TEST
# ==========================================

if __name__ == "__main__":

    # Import existing ingestion modules
    sys.path.insert(0, str(Path(__file__).resolve().parent))

    from document_reader import read_folder
    from chunking import process_documents
    from embedding import generate_embeddings, model

    print("\nReading SQL knowledge documents...")

    # IMPORTANT:
    # Keep this path consistent with your working document_reader.py.
    # Your current PDF is outside the project folder.
    # Use its actual parent folder for this test.
    document_folder = Path(
        r"C:\Users\Scita\Desktop\New folder (3)"
    )

    documents = read_folder(str(document_folder))

    if not documents:
        raise RuntimeError(
            f"No documents found in: {document_folder}"
        )

    # Generate chunks
    chunks = process_documents(documents)

    # Generate embeddings
    embeddings = generate_embeddings(chunks)

    # Store in ChromaDB
    store_embeddings(chunks, embeddings)

    # Verify records
    verify_storage()

    # Test semantic search
    test_question = "How do I retrieve data from a database using SQL?"

    print("\nSearch question:", test_question)

    query_embedding = model.encode(
        test_question,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    search_knowledge(query_embedding, top_k=3)

    print("\nCHROMADB TEST COMPLETED")