# SQL AI Agent

An AI-powered SQL assistant that uses Retrieval-Augmented Generation (RAG), ChromaDB, Sentence Transformers, and a locally running Large Language Model (LLM) to understand SQL questions and generate SQL queries.

The system retrieves relevant information from SQL documentation and uses that knowledge to generate SQL queries with explanations.

## Features

- SQL knowledge ingestion from PDF and other document formats.
- Automatic text extraction and document chunking.
- Semantic embeddings using Sentence Transformers.
- Vector storage and retrieval using ChromaDB.
- Context-aware SQL query generation.
- Local LLM integration using Ollama.
- SQL query explanations.
- Support for SQL documentation-based knowledge retrieval.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10 | Main programming language |
| Sentence Transformers | Text embedding generation |
| all-MiniLM-L6-v2 | Embedding model |
| ChromaDB | Vector database |
| PyMuPDF | PDF text extraction |
| python-docx | DOCX document processing |
| Pandas | CSV processing |
| LangChain Text Splitters | Document chunking |
| Ollama | Local LLM runtime |
| Qwen2.5-Coder 3B | SQL generation model |
| Requests | Ollama API communication |

## Project Architecture

```text
SQL AI Agent
     |
     v
Knowledge Base
     |
     v
Document Reader
     |
     v
Document Chunking
     |
     v
Embedding Generation
     |
     v
ChromaDB Vector Storage
     |
     v
User Question
     |
     v
Retriever
     |
     v
Relevant SQL Knowledge
     |
     v
Prompt Construction
     |
     v
Ollama - Qwen2.5-Coder
     |
     v
Generated SQL Query
     |
     v
SQL Explanation
```

## Project Structure

```text
SQL-AI-AGENT/
│
├── knowledge_base/
│   ├── documents/
│   └── database_schemas/
│
├── vector_db/
│
├── models/
│
├── ingestion/
│   ├── document_reader.py
│   ├── chunking.py
│   ├── embedding.py
│   └── vector_store.py
│
├── agent/
│   ├── retriever.py
│   ├── sql_generator.py
│   └── sql_validator.py
│
├── database/
│   └── metadata.db
│
├── api/
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: Some directories and files represent planned components and may not yet be implemented.*

## Prerequisites

Install the following software:

1. Python 3.10
2. Git
3. Ollama
4. GitHub account (optional)

### Install Ollama

Download Ollama for Windows:

https://ollama.com/download/windows

After installation, open PowerShell and verify:

```powershell
ollama --version
```

Download the coding model:

```powershell
ollama pull qwen2.5-coder:3b
```

Verify the installed model:

```powershell
ollama list
```

Expected model:

```text
qwen2.5-coder:3b
```

Ollama normally runs as a background application on Windows.

If the server is not running, start it using:

```powershell
ollama serve
```

If port 11434 is already occupied, Ollama may already be running.

## Installation

### Step 1: Clone the repository

```powershell
git clone https://github.com/praveen2003datascience/SQL-Agent.git
```

Navigate into the project:

```powershell
cd SQL-Agent
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install PyTorch CPU dependencies:

```powershell
python -m pip install torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cpu
```

Install the remaining dependencies:

```powershell
python -m pip install sentence-transformers chromadb pymupdf python-docx pandas langchain-text-splitters requests
```

## Configuration

### 1. Add SQL documents

Place your SQL learning documents inside:

```text
knowledge_base/documents/
```

Supported document formats:

- PDF
- TXT
- DOCX
- SQL
- CSV
- Markdown

For scanned PDFs, OCR may be required.

### 2. Configure the document folder

In `ingestion/vector_store.py`, configure the document folder path to point to your knowledge base:

```python
document_folder = PROJECT_ROOT / "knowledge_base" / "documents"
```

Make sure the folder contains your SQL documentation before running ingestion.

### 3. Configure the embedding model

The embedding model is configured in:

`ingestion/embedding.py`

```python
MODEL_NAME = "all-MiniLM-L6-v2"
```

### 4. Configure the LLM

In `agent/sql_generator.py`:

```python
OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL_NAME = "qwen2.5-coder:3b"

SQL_DIALECT = "Oracle"

TOP_K = 5
```

You can change the SQL dialect depending on your database requirements.

## How to Run the Project

Run the components in the following order.

### Step 1: Document Ingestion

Navigate to the project root directory:

```powershell
cd SQL-Agent
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Run the vector storage and ingestion pipeline:

```powershell
python ingestion/vector_store.py
```

This performs the following operations:

1. Reads SQL documentation.
2. Extracts text from documents.
3. Splits documents into smaller chunks.
4. Generates embeddings.
5. Stores embeddings in ChromaDB.
6. Performs a sample semantic search.

The generated vector database is stored in:

```text
vector_db/
```

### Step 2: Test the Retriever

Run:

```powershell
python agent/retriever.py
```

The retriever:

1. Loads the embedding model.
2. Connects to ChromaDB.
3. Converts the user question into an embedding.
4. Searches for relevant SQL knowledge.
5. Returns the most relevant document chunks.

Example questions:

```text
What is the difference between INNER JOIN and LEFT JOIN?

How can I retrieve data using SELECT?

What is an index in SQL?
```

### Step 3: Run the SQL Generator

Make sure Ollama is running.

Check installed models:

```powershell
ollama list
```

If necessary, download the model:

```powershell
ollama pull qwen2.5-coder:3b
```

Run the SQL generator:

```powershell
python agent/sql_generator.py
```

The SQL generator performs the following operations:

1. Accepts a user question.
2. Retrieves relevant SQL knowledge from ChromaDB.
3. Constructs a prompt using the retrieved context.
4. Sends the prompt to Ollama.
5. Generates an SQL query.
6. Returns the SQL query and explanation.

Example question:

```text
Find all employees who receive the minimum salary.
```

Example generated SQL:

```sql
SELECT *
FROM employees
WHERE salary = (
    SELECT MIN(salary)
    FROM employees
);
```

Example explanation:

The subquery identifies the minimum salary from the employees table. The outer query retrieves all employees receiving that salary.

Note: `employees` and `salary` are assumed names. Actual table and column names require a database schema.

## Troubleshooting

### 1. Ollama command not recognized

Error:

```text
ollama is not recognized as the name of a cmdlet
```

Solution:

Install Ollama for Windows and restart PowerShell.

### 2. Ollama server connection error

Error:

```text
Cannot connect to Ollama
```

Solution:

Check whether Ollama is running:

```powershell
ollama list
```

If necessary, start the server:

```powershell
ollama serve
```

### 3. Model not found

Error:

```text
Model not found
```

Solution:

```powershell
ollama pull qwen2.5-coder:3b
```

### 4. ChromaDB collection not found

Make sure you have executed:

```powershell
python ingestion/vector_store.py
```

before running the retriever or SQL generator.

### 5. Python dependency errors

Make sure your virtual environment is activated:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install missing dependencies using:

```powershell
python -m pip install -r requirements.txt
```

## Current Development Status

| Component | Status |
|---|---|
| Document Reader | Completed |
| Document Chunking | Completed |
| Embedding Generation | Completed |
| ChromaDB Integration | Completed |
| Semantic Retriever | Completed |
| Ollama Integration | In Progress |
| SQL Generator | In Progress |
| SQL Validator | Planned |
| Database Schema Integration | Planned |
| FastAPI Backend | Planned |
| Streamlit Frontend | Planned |
| Automatic Knowledge Ingestion | Planned |

## Future Enhancements

- SQL syntax validation using SQLGlot.
- Database schema-aware SQL generation.
- Support for multiple SQL dialects.
- Database connectivity and query execution with user approval.
- FastAPI backend integration.
- Streamlit interactive frontend.
- Automatic document ingestion.
- Retrieval accuracy improvements and reranking.
- Conversation history and context management.

## Important Notes

- This project uses RAG rather than training an LLM from scratch.
- SQL documents are converted into embeddings and stored in ChromaDB.
- Ollama runs the language model locally.
- Generated SQL queries are not automatically executed.
- Without an actual database schema, generated table and column names may be assumptions.
- Do not upload API keys, passwords, private database information, or unnecessary model files to GitHub.

## Author

**Praveen Thamizharasan**

GitHub: https://github.com/praveen2003datascience

---

**Project:** SQL AI Agent  
**Language:** Python  
**Architecture:** Retrieval-Augmented Generation (RAG)  
**LLM Runtime:** Ollama