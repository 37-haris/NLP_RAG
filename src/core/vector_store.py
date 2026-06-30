from typing import List, Tuple, Optional

from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_ollama  import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


from src import config

def get_embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(
        model=config.EMBEDDING_MODEL,
        base_url=config.OLLAMA_BASE_URL,
    )


def get_vector_store(embeddings: Optional(OllamaEmbeddings)=None) -> Chroma:
    """Open (or create) the persistent Chroma collection."""
    return Chroma(
        collection_name=config.COLLECTION_NAME,
        embedding_function=embeddings or get_embeddings(),
        persist_directory=config.CHROMA_PERSIST_DIR,
    )

def chunk_documents(docs: List[Document]) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        add_start_index=True,
    )
    return splitter.split_documents(docs)

def ingest(docs: List[Document]) -> int:
    """
    Chunk → embed → store.
    Returns the number of chunks written.
    """
    if not docs:
        raise ValueError("No documents to ingest.")
    chunks = chunk_documents(docs)
    Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        collection_name=config.COLLECTION_NAME,
        persist_directory=config.CHROMA_PERSIST_DIR,
    )
    return len(chunks)

def search(query: str, k: int = config.TOP_K) -> List[Document]:
    return get_vector_store().similarity_search(query, k=k)


def search_with_scores(query: str, k: int = config.TOP_K) -> List[Tuple[Document, float]]:
    return get_vector_store().similarity_search_with_score(query, k=k)


def collection_stats() -> dict:
    """Return collection name and total vector count."""
    store  = get_vector_store()
    client = store._client
    try:
        col   = client.get_collection(config.COLLECTION_NAME)
        count = col.count()
    except Exception:
        count = 0
    return {"collection": config.COLLECTION_NAME, "count": count}
 
 
def reset():
    """Delete all vectors in the collection."""
    store = get_vector_store()
    store.delete_collection()