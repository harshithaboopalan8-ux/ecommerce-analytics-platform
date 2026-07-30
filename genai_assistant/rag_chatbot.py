"""
GenAI Query Assistant for the E-Commerce Sales Intelligence Platform.

Two capabilities:
1. RAG over your written analysis findings (analysis_notes.md) using
   FAISS + LangChain -- ask questions like "what drove the Q2 dip?"
   and get answers grounded in your actual analysis, not hallucinated.
2. Text-to-SQL -- ask a business question in plain English, get back
   a runnable SQL query against the schema in sql/schema.sql.

Setup:
    pip install langchain langchain-community faiss-cpu anthropic sentence-transformers
    export ANTHROPIC_API_KEY=your_key

Usage:
    python rag_chatbot.py
    > What segment of customers should we prioritize for retention?
    > Which product categories have delivery problems?
    > /sql: what was total revenue by month last year?
"""

import os
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
import anthropic

ANALYSIS_NOTES_PATH = "analysis_notes.md"
SCHEMA_PATH = "../sql/schema.sql"

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env


def build_vectorstore():
    """Chunks and embeds the written analysis notes for retrieval."""
    loader = TextLoader(ANALYSIS_NOTES_PATH)
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=80)
    chunks = splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return FAISS.from_documents(chunks, embeddings)


def answer_from_analysis(question, vectorstore, k=3):
    """RAG: retrieve relevant analysis chunks, then answer grounded in them."""
    relevant_docs = vectorstore.similarity_search(question, k=k)
    context = "\n\n---\n\n".join(d.page_content for d in relevant_docs)

    prompt = f"""You are a data analyst assistant. Answer the question using
ONLY the context below, drawn from actual project analysis notes. If the
context doesn't contain the answer, say so honestly rather than guessing.

Context:
{context}

Question: {question}

Answer concisely, citing the specific numbers/findings from the context."""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def question_to_sql(question):
    """Text-to-SQL: translate a plain-English business question into SQL
    against the known schema."""
    with open(SCHEMA_PATH) as f:
        schema = f.read()

    prompt = f"""Given this MySQL schema:

{schema}

Write a single MySQL query that answers this business question:
"{question}"

Use appropriate joins, aggregations, or window functions as needed.
Return ONLY the SQL query, no explanation, no markdown fences."""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text.strip()


def main():
    print("Building knowledge base from analysis_notes.md ...")
    vectorstore = build_vectorstore()
    print("Ready. Ask a business question, or prefix with '/sql:' for text-to-SQL.\n")

    while True:
        try:
            question = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not question:
            continue
        if question.lower() in ("exit", "quit"):
            break

        if question.startswith("/sql:"):
            q = question[len("/sql:"):].strip()
            print("\n" + question_to_sql(q) + "\n")
        else:
            print("\n" + answer_from_analysis(question, vectorstore) + "\n")


if __name__ == "__main__":
    main()
