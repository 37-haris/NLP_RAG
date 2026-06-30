"""
core/rag_chain.py
Builds the LangChain RAG chain and exposes ask_with_sources().
"""

from typing import List, Dict, Any

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from src import config
from src.core.vector_store import get_vector_store, search


def _format_docs(docs) -> str:
    parts = []
    for i, doc in enumerate(docs, 1):
        src = doc.metadata.get("source", "unknown")
        parts.append(f"[{i}] Source: {src}\n{doc.page_content}")
    return "\n\n---\n\n".join(parts)


def build_chain(k: int = config.TOP_K):
    """Return a runnable RAG chain. Input: str question. Output: str answer."""
    retriever = get_vector_store().as_retriever(search_kwargs={"k": k})

    prompt = ChatPromptTemplate.from_messages([
        ("system", config.SYSTEM_PROMPT),
        ("human", "Context:\n{context}\n\nQuestion: {question}"),
    ])

    llm = ChatOllama(
        model=config.LLM_MODEL,
        base_url=config.OLLAMA_BASE_URL,
        temperature=0.1,
    )

    return (
        {
            "context":  retriever | _format_docs,
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )


def ask_with_sources(question: str, k: int = config.TOP_K) -> Dict[str, Any]:
    """
    Run the full RAG pipeline.
    Returns {"question", "answer", "sources"} where sources is a list of
    {"content": str, "metadata": dict} dicts.
    """
    chain   = build_chain(k=k)
    answer  = chain.invoke(question)
    sources = search(question, k=k)

    return {
        "question": question,
        "answer":   answer,
        "sources": [
            {"content": d.page_content, "metadata": d.metadata}
            for d in sources
        ],
    }