import sys
from pathlib import Path

import requests


# =====================================================
# PROJECT CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AGENT_DIR = Path(__file__).resolve().parent

OLLAMA_URL = "http://localhost:4000/api/generate"

MODEL_NAME = "qwen2.5-coder:3b"

SQL_DIALECT = "Oracle"

TOP_K = 5

REQUEST_TIMEOUT = 300


# =====================================================
# IMPORT RETRIEVER
# =====================================================

if str(AGENT_DIR) not in sys.path:
    sys.path.insert(0, str(AGENT_DIR))

from retriever import retrieve_context


# Python interprets the triple backticks section incorrectly because the prompt contains nested triple quotes.

### Fix

#Replace your `build_sql_prompt()` function with this corrected version:


def build_sql_prompt(question, retrieved_context):

    context_parts = []

    for index, result in enumerate(retrieved_context, start=1):

        metadata = result.get("metadata", {})

        context_parts.append(
            f"""
Knowledge {index}

Document: {metadata.get('filename', 'Unknown')}
Page: {metadata.get('page', 'Unknown')}

Content:
{result.get('content', '')}
"""
        )

    context = (
        "\n".join(context_parts)
        if context_parts
        else "No relevant SQL knowledge retrieved."
    )

    prompt = f"""
You are an expert SQL developer.

Generate accurate SQL queries based on the user's question.

DATABASE DIALECT:
{SQL_DIALECT}

USER QUESTION:
{question}

RETRIEVED SQL KNOWLEDGE:
{context}

INSTRUCTIONS:

1. Understand the user's question.
2. Generate SQL using the specified database dialect.
3. Use retrieved knowledge when relevant.
4. Do not invent table or column names as confirmed facts.
5. If no database schema is provided, identify assumed names.
6. Use general SQL knowledge if retrieved context is insufficient.
7. Never claim that you executed the query.
8. Explain the generated SQL clearly.
9. Generate one best solution.

RESPONSE FORMAT:

SQL QUERY:

SQL code goes here.

EXPLANATION:

Explain how the query works.

ASSUMPTIONS:

Mention assumed table names and column names.
"""

    return prompt