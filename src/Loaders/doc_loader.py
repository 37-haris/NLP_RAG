"""
loaders/document_loader.py
Auto-detects source type and returns LangChain Documents.
Supports: PDF · Web URL · Plain text / Markdown · CSV
"""

from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    WebBaseLoader,
    TextLoader,
    CSVLoader,
    UnstructuredMarkdownLoader,
)


def load_pdf(path: str) -> List[Document]:
    docs = PyPDFLoader(path).load()
    for doc in docs:
        doc.metadata["source_type"] = "pdf"
    return docs


def load_url(url: str) -> List[Document]:
    docs = WebBaseLoader(url).load()
    for doc in docs:
        doc.metadata["source_type"] = "html"
        doc.metadata["url"] = url
    return docs


def load_text(path: str) -> List[Document]:
    ext = Path(path).suffix.lower()
    loader = UnstructuredMarkdownLoader(path) if ext == ".md" else TextLoader(path, encoding="utf-8")
    docs = loader.load()
    for doc in docs:
        doc.metadata["source_type"] = "text"
    return docs


def load_csv(path: str, content_col: str = None) -> List[Document]:
    kwargs = {"source_column": content_col} if content_col else {}
    docs = CSVLoader(path, **kwargs).load()
    for doc in docs:
        doc.metadata["source_type"] = "csv"
    return docs


def load_document(source: str, **kwargs) -> List[Document]:
    """
    Auto-detect and load a single source.
    source: file path OR http/https URL
    """
    src = source.strip()
    if src.startswith("http://") or src.startswith("https://"):
        return load_url(src)

    ext = Path(src).suffix.lower()
    dispatch = {
        ".pdf": load_pdf,
        ".txt": load_text,
        ".md":  load_text,
        ".csv": lambda p: load_csv(p, **kwargs),
    }
    fn = dispatch.get(ext)
    if fn is None:
        raise ValueError(f"Unsupported file type '{ext}'. Supported: .pdf .txt .md .csv or URL.")
    return fn(src)


def load_documents(sources: List[str], **kwargs) -> List[Document]:
    """Load multiple sources; returns flat list, skips failures gracefully."""
    all_docs: List[Document] = []
    errors: List[str] = []
    for src in sources:
        try:
            all_docs.extend(load_document(src, **kwargs))
        except Exception as e:
            errors.append(f"{src}: {e}")
    return all_docs, errors