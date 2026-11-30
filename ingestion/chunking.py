import os

from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# CHUNKING CONFIGURATION
# ==========================================

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 200


# ==========================================
# INITIALIZE TEXT SPLITTER
# ==========================================

text_splitter = RecursiveCharacterTextSplitter(

    chunk_size=CHUNK_SIZE,

    chunk_overlap=CHUNK_OVERLAP,

    separators=[
        "\n\n",
        "\n",
        ". ",
        " ",
        ""
    ],

    length_function=len

)


# ==========================================
# SPLIT DOCUMENT CONTENT
# ==========================================

def split_document(document):

    content = document["content"]

    filename = document["filename"]

    file_path = document["file_path"]

    extension = os.path.splitext(filename)[1].lower()

    chunks = []


    # --------------------------------------
    # SQL FILE HANDLING
    # --------------------------------------

    if extension == ".sql":

        statements = content.split(";")

        for statement in statements:

            statement = statement.strip()

            if not statement:

                continue

            # Keep complete SQL statements together
            statement_chunks = text_splitter.split_text(statement)

            for chunk in statement_chunks:

                chunks.append(chunk)


    # --------------------------------------
    # NORMAL DOCUMENT HANDLING
    # --------------------------------------

    else:

        pages = content.split("\nPage ")

        for page_content in pages:

            if not page_content.strip():

                continue

            lines = page_content.split("\n", 1)

            if len(lines) == 2 and lines[0].isdigit():

                page_number = int(lines[0])

                page_text = lines[1]

            else:

                page_number = None

                page_text = page_content

            page_chunks = text_splitter.split_text(page_text)

            for chunk in page_chunks:

                chunks.append({

                    "content": chunk,

                    "page": page_number

                })


    # --------------------------------------
    # ADD METADATA
    # --------------------------------------

    final_chunks = []

    for index, chunk in enumerate(chunks):

        if isinstance(chunk, str):

            chunk_content = chunk

            page_number = None

        else:

            chunk_content = chunk["content"]

            page_number = chunk["page"]


        final_chunks.append({

            "chunk_id": f"{filename}_{index}",

            "filename": filename,

            "file_path": file_path,

            "page": page_number,

            "content": chunk_content

        })


    return final_chunks


# ==========================================
# PROCESS MULTIPLE DOCUMENTS
# ==========================================

def process_documents(documents):

    all_chunks = []

    for document in documents:

        print(f"\nProcessing: {document['filename']}")

        chunks = split_document(document)

        all_chunks.extend(chunks)

        print(f"Chunks created: {len(chunks)}")


    print("\n================================")

    print("TOTAL DOCUMENTS:", len(documents))

    print("TOTAL CHUNKS:", len(all_chunks))

    print("================================")


    return all_chunks


# ==========================================
# TESTING
# ==========================================

if __name__ == "__main__":

    from document_reader import read_folder

    folder_path = r"C:\Users\Scita\Desktop\New folder (3)"

    documents = read_folder(folder_path)

    chunks = process_documents(documents)


    print("\nCHUNK PREVIEW")

    for chunk in chunks[:5]:

        print("\n-----------------------------")

        print("Chunk ID:", chunk["chunk_id"])

        print("Document:", chunk["filename"])

        print("Page:", chunk["page"])

        print("Content:")

        print(chunk["content"])

