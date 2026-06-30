# RAG Chat — LangChain · ChromaDB · Ollama

A fully local Retrieval-Augmented Generation chat app.  
No API keys. No cloud. Everything runs on your machine.

```
┌─────────────────────────────────────────────────────┐
│  Sidebar                  │  Chat area               │
│  ─────────────────────    │  ──────────────────────  │
│  📊 Stats (vectors/files) │  💬 Conversation history │
│  📁 Upload PDF/TXT/MD/CSV │  🤖 Answers with sources │
│  🌐 Fetch a web URL       │  📎 Source badges        │
│  ⚙️  Options (top-k etc.) │  📄 Passage previews     │
│  🗑️  Clear / Wipe         │                          │
└─────────────────────────────────────────────────────┘
```

---

## Prerequisites

1. **Python 3.11+**
2. **Ollama** → https://ollama.com/download

```bash
# Pull the two required models
ollama pull llama3.2           # LLM for generation
ollama pull nomic-embed-text   # Embedding model
```

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Run

```bash
streamlit run app.py
```

Opens at **http://localhost:8501**

---

## Project layout

```
rag_chat/
├── app.py                     # Streamlit UI (single entry point)
├── config.py                  # All settings — edit here to tune
├── requirements.txt
├── loaders/
│   └── document_loader.py     # PDF · URL · TXT/MD · CSV loaders
└── core/
    ├── vector_store.py        # Chroma: ingest, search, reset, stats
    └── rag_chain.py           # LangChain chain: retrieve → prompt → LLM
```

---

## Configuration (`config.py`)

| Setting | Default | What it does |
|---------|---------|--------------|
| `LLM_MODEL` | `llama3.2` | Any model you've pulled with `ollama pull` |
| `EMBEDDING_MODEL` | `nomic-embed-text` | Must stay the same after first ingest |
| `CHUNK_SIZE` | `512` | Characters per chunk — try 256–1024 |
| `CHUNK_OVERLAP` | `64` | Overlap between chunks (~10–15% of size) |
| `TOP_K` | `5` | Default chunks retrieved per query |
| `CHROMA_PERSIST_DIR` | `./chroma_db` | Where vectors are stored on disk |

> **Important:** if you change `EMBEDDING_MODEL`, click **Wipe store** in the UI
> and re-ingest all documents — old and new embeddings are not compatible.

---

## Tuning tips

- **Answers feel incomplete** → raise `CHUNK_SIZE` or `TOP_K`
- **Answers contain irrelevant info** → lower `TOP_K` or `CHUNK_SIZE`
- **Slow on large documents** → use a faster embedding model (`all-minilm`)
- **Hallucinations** → set `temperature=0` in `core/rag_chain.py`