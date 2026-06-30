# ollama

OLLAMA_BASE_URL = "http://localhost:11434"
LLM_MODEL = "mistral"
EMBEDDING_MODEL = "nomic-embed-text"

# chroma
CHROMA_PERSIST_DIR = "./chroma_db"
COLLECTION_NAME = "rag_docs"


# chunking

CHUNK_SIZE = 512
CHUNK_OVERLAP = 64

# retrieval
TOP_K = 5


#Generation

SYSTEM_PROMPT = ("you are a helpful assistant. Answer the user's questions using only the" \
"context provided below. IF the context does not contain enough information" \
"to answer confidently, say so clearly - do not invest facts." \
"At the end of you answer always list the sources documents you used." \
"If the user ask dangeruse and sexual questions please stop them and tell them you are not alowed to answer for this kind of questions "
)