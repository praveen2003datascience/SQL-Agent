import os
import sys
from pathlib import Path

from sentence_transformers import SentenceTransformer


# ==========================================
# CONFIGURATION
# ==========================================

MODEL_NAME = "all-MiniLM-L6-v2"

BATCH_SIZE = 32

PROJECT_ROOT = Path(__file__).resolve().parents[1]


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

print("\nLoading embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("[SUCCESS] Embedding model loaded")

print("Model:", MODEL_NAME)

print("Embedding Dimensions:", model.get_sentence_embedding_dimension())


# ==========================================
# GENERATE EMBEDDINGS
# ==========================================

def generate_embeddings(chunks):

    if not chunks:
        print("[WARNING] No chunks available")
        return []

    texts = [chunk["content"] for chunk in chunks]

    print("\nGenerating embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    print("\n[SUCCESS] Embeddings generated")

    print("Total chunks:", len(chunks))

    print("Embedding shape:", embeddings.shape)

    return embeddings


# ==========================================
# MAIN TEST
# ==========================================

if __name__ == "__main__":

    # Import chunking module
    sys.path.insert(0, str(Path(__file__).resolve().parent))

    from chunking import process_documents
    from document_reader import read_folder

    # Read documents
    document_folder = r"C:\Users\Scita\Desktop\New folder (3)"

    # Generate chunks using your existing pipeline
    documents = read_folder(str(document_folder))

    chunks = process_documents(documents)

    # Generate embeddings
    embeddings = generate_embeddings(chunks)

    # Display sample result
    if len(embeddings) > 0:

        print("\n================================")
        print("EMBEDDING PREVIEW")
        print("================================")

        print("First chunk:")
        print(chunks[0]["content"])

        print("\nFirst 10 embedding values:")
        print(embeddings[0][:10])

        print("\nEmbedding vector length:")
        print(len(embeddings[0]))

        print("\n================================")
        print("EMBEDDING TEST COMPLETED")
        print("================================")