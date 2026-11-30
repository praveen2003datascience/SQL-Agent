import os
import pymupdf
import pandas as pd

from docx import Document


SUPPORTED_EXTENSIONS = [
    ".pdf",
    ".txt",
    ".docx",
    ".sql",
    ".csv",
    ".md"
]

def read_pdf(file_path):

    text = ""

    pdf = pymupdf.open(file_path)

    print(f"\nProcessing PDF: {file_path}")
    print(f"Total Pages: {len(pdf)}")

    for page_number, page in enumerate(pdf):

        page_text = page.get_text("text")

        if page_text.strip():

            text += f"\nPage {page_number + 1}\n"
            text += page_text

        else:

            print(
                f"[WARNING] No extractable text "
                f"on page {page_number + 1}"
            )

    pdf.close()

    if not text.strip():

        print(
            "[WARNING] PDF contains no extractable text. "
            "OCR may be required."
        )

    return text


def read_txt(file_path):

    with open(file_path, "r", encoding="utf-8") as file:

        return file.read()


def read_docx(file_path):

    document = Document(file_path)

    text = []

    for paragraph in document.paragraphs:

        if paragraph.text.strip():

            text.append(paragraph.text)

    # Extract table content too
    for table in document.tables:

        for row in table.rows:

            row_text = [
                cell.text.strip()
                for cell in row.cells
            ]

            text.append(" | ".join(row_text))

    return "\n".join(text)


def read_csv(file_path):

    dataframe = pd.read_csv(file_path)

    return dataframe.to_string(index=False)


def read_document(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":

        return read_pdf(file_path)

    elif extension in [".txt", ".sql", ".md"]:

        return read_txt(file_path)

    elif extension == ".docx":

        return read_docx(file_path)

    elif extension == ".csv":

        return read_csv(file_path)

    else:

        raise ValueError(
            f"Unsupported document format: {extension}"
        )


def read_folder(folder_path):

    documents = []

    for root, dirs, files in os.walk(folder_path):

        for filename in files:

            file_path = os.path.join(root, filename)

            extension = os.path.splitext(filename)[1].lower()

            if extension not in SUPPORTED_EXTENSIONS:

                continue

            try:

                content = read_document(file_path)

                if content.strip():

                    documents.append({

                        "filename": filename,

                        "file_path": file_path,

                        "content": content

                    })

                    print(f"[SUCCESS] Read: {filename}")

                else:

                    print(f"[WARNING] Empty document: {filename}")

            except Exception as error:

                print(f"[ERROR] {filename}: {error}")

    return documents


if __name__ == "__main__":

    folder = r"C:\Users\Scita\Desktop\New folder (3)"

    documents = read_folder(folder)

    print("\nTotal documents:", len(documents))

    for document in documents:

        print("\nDocument:", document["filename"])

        print("Content preview:")

        print(document["content"][:500])