import os
import tempfile
import streamlit as st
from pathlib import Path

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RAG Chat",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Styles ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400&display=swap');
 
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
 
/* ── App background ── */
[data-testid="stAppViewContainer"] > .main { background: #0d1117; }
[data-testid="stHeader"] { background: transparent; }
 
/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #010409;
    border-right: 1px solid #21262d;
}
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span { color: #8b949e !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #e6edf3 !important;
    font-weight: 600;
}
 
/* ── Sidebar buttons ── */
[data-testid="stSidebar"] .stButton button {
    width: 100%;
    border-radius: 8px;
    font-weight: 500;
    font-size: 0.85rem;
    transition: all 0.15s;
    border: 1px solid #30363d;
    background: #161b22;
    color: #c9d1d9;
}
[data-testid="stSidebar"] .stButton button:hover {
    border-color: #58a6ff;
    color: #58a6ff;
}
 
/* ── Primary button override ── */
[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background: #1f6feb;
    border-color: #1f6feb;
    color: #ffffff;
}
[data-testid="stSidebar"] .stButton button[kind="primary"]:hover {
    background: #388bfd;
    border-color: #388bfd;
    color: #ffffff;
}
 
/* ── Stat cards ── */
.stat-card {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 10px;
    padding: 14px 10px 10px;
    text-align: center;
}
.stat-num { font-size: 1.8rem; font-weight: 600; color: #58a6ff; line-height: 1.1; }
.stat-lbl { font-size: 0.72rem; color: #484f58; margin-top: 3px; text-transform: uppercase; letter-spacing: 0.05em; }
 
/* ── Section labels ── */
.sec-label {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #484f58;
    margin: 18px 0 8px;
}
 
/* ── Source badge ── */
.src-badge {
    display: inline-block;
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 6px;
    padding: 3px 9px;
    font-size: 0.74rem;
    color: #8b949e;
    margin: 2px 3px 2px 0;
    font-family: 'JetBrains Mono', monospace;
    white-space: nowrap;
    max-width: 200px;
    overflow: hidden;
    text-overflow: ellipsis;
}
 
/* ── File uploader ── */
[data-testid="stFileUploader"] > div {
    background: #0d1117 !important;
    border: 1px dashed #30363d !important;
    border-radius: 10px !important;
}
[data-testid="stFileUploader"] span { color: #8b949e !important; }
 
/* ── URL text input ── */
[data-testid="stSidebar"] input[type="text"] {
    background: #0d1117 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
    color: #e6edf3 !important;
    font-size: 0.85rem !important;
}
 
/* ── Slider ── */
[data-testid="stSidebar"] [data-testid="stSlider"] div[role="slider"] {
    background: #1f6feb !important;
}
 
/* ── Toggle ── */
[data-testid="stSidebar"] [data-testid="stCheckbox"] span { color: #c9d1d9 !important; }
 
/* ── Divider ── */
hr { border-color: #21262d !important; margin: 12px 0 !important; }
 
/* ── Chat input ── */
[data-testid="stChatInput"] textarea {
    background: #161b22 !important;
    color: #e6edf3 !important;
    border: 1px solid #30363d !important;
    border-radius: 12px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.93rem !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color: #1f6feb !important;
    box-shadow: 0 0 0 3px rgba(31,111,235,0.15) !important;
}
[data-testid="stChatInput"] button {
    background: #1f6feb !important;
    border-radius: 8px !important;
}
 
/* ── Chat bubbles ── */
.bubble-row {
    display: flex;
    gap: 12px;
    margin: 6px 0 18px;
    align-items: flex-start;
    max-width: 900px;
}
.bubble-row.user { flex-direction: row-reverse; margin-left: auto; }
 
.avatar {
    width: 34px; height: 34px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px;
    flex-shrink: 0;
    margin-top: 2px;
}
.avatar.user { background: #1f6feb; }
.avatar.bot  { background: #161b22; border: 1px solid #30363d; }
 
.bubble {
    padding: 12px 16px;
    border-radius: 16px;
    font-size: 0.91rem;
    line-height: 1.7;
    word-break: break-word;
    max-width: 78%;
}
.bubble.user {
    background: #1f6feb;
    color: #fff;
    border-bottom-right-radius: 4px;
}
.bubble.bot {
    background: #161b22;
    color: #c9d1d9;
    border: 1px solid #21262d;
    border-bottom-left-radius: 4px;
}
 
/* ── Source strip under bot bubble ── */
.source-strip {
    margin: -10px 0 6px 46px;
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
}
 
/* ── Empty state ── */
.empty-state {
    text-align: center;
    padding: 64px 20px;
    color: #30363d;
}
.empty-state .icon { font-size: 3rem; margin-bottom: 16px; }
.empty-state p { font-size: 0.92rem; color: #484f58; margin-top: 8px; }
 
/* ── Page title ── */
.page-title {
    color: #e6edf3;
    font-size: 1.4rem;
    font-weight: 600;
    margin-bottom: 2px;
}
.page-sub { color: #484f58; font-size: 0.84rem; margin-bottom: 0; }
 
/* ── Expander ── */
[data-testid="stExpander"] {
    background: #0d1117 !important;
    border: 1px solid #21262d !important;
    border-radius: 8px !important;
    margin: 0 0 16px 46px !important;
}
[data-testid="stExpander"] summary { color: #484f58 !important; font-size: 0.8rem !important; }
[data-testid="stExpander"] p, [data-testid="stExpander"] div { color: #8b949e !important; font-size: 0.82rem !important; }
 
/* ── Spinner ── */
.stSpinner > div { border-top-color: #58a6ff !important; }
 
/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #21262d; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)
 

# session state

for key, default in {
    "messages": [],
    "ingested_file": [],
    "vector_count": 0,
    "show_sources": True,
    "top_k": 5,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# Pipeline(cache and load once)

@st.cache_resource(show_spinner=False)
def get_pipeline():
    from src.Loaders.doc_loader import load_documents
    from src.core.vector_store import ingest, collection_stats, reset
    from src.core.rag_chain import ask_with_sources
    return{
        "load": load_documents,
        "ingest": ingest,
        "stats": collection_stats,
        "reset": reset,
        "ask": ask_with_sources,
    }

# helper

def refresh_stats():
    try:
        st.session_state.vector_count = get_pipeline()["stats"]()["count"]
    except Exception:
        st.session_state.vector_count = 0

def short_name(source: str) -> str:
    if source.startswith("http"):
        return source.split("//")[-1][:40]
    return Path(source).name

def render_bubble(role: str, content: str, sources: list = None):
    avatar = "🧑" if role == "user" else "🤖"
    st.markdown(
        f"""<div class="bubble-row {role}">
              <div class="avatar {role}">{avatar}</div>
              <div class="bubble {role}">{content}</div>
            </div>""",
        unsafe_allow_html=True,
    )
    if role == "bot" and sources and st.session_state.show_sources:
        badges = "".join(
            f'<span class="src-badge" title="{s["metadata"].get("source","")}">'
            f'📎 {short_name(s["metadata"].get("source","?"))}</span>'
            for s in sources
        )
        st.markdown(
            f'<div class="source-strip">{badges}</div>',
            unsafe_allow_html=True,
        )
        with st.expander(f"View {len(sources)} source passage(s)", expanded=False):
            for i, s in enumerate(sources, 1):
                meta    = s["metadata"]
                src     = meta.get("source", "unknown")
                pg      = f'  ·  page {meta["page"]}' if "page" in meta else ""
                preview = s["content"][:500]
                if len(s["content"]) > 500:
                    preview += "…"
                st.markdown(
                    f"**[{i}]** `{short_name(src)}{pg}`\n\n"
                    f"<span style='color:#8b949e;font-size:0.82rem'>{preview}</span>",
                    unsafe_allow_html=True,
                )
                if i < len(sources):
                    st.divider()
 

 #sidebar

with st.sidebar:
    st.markdown("## 🔍 RAG Chat")

    #  Stats 
    refresh_stats()
    c1, c2 = st.columns(2)
    c1.markdown(
        f"<div class='stat-card'>"
        f"<div class='stat-num'>{st.session_state.vector_count}</div>"
        f"<div class='stat-lbl'>Vectors</div></div>",
        unsafe_allow_html=True,
    )
    c2.markdown(
        f"<div class='stat-card'>"
        f"<div class='stat-num'>{len(st.session_state.ingested_file)}</div>"
        f"<div class='stat-lbl'>Sources</div></div>",
        unsafe_allow_html=True,
    )

    st.divider()

# Upload files 
    st.markdown("<div class='sec-label'>Upload documents</div>", unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Drop files here",
        type=["pdf", "txt", "md", "csv"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
 
    if uploaded:
        if st.button("⚡  Ingest files", type="primary"):
            p         = get_pipeline()
            tmp_paths = []
 
            with st.spinner("Saving files…"):
                for f in uploaded:
                    suffix = Path(f.name).suffix
                    tmp    = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
                    tmp.write(f.read())
                    tmp.close()
                    tmp_paths.append((tmp.name, f.name))
 
            with st.spinner(f"Ingesting {len(tmp_paths)} file(s)…"):
                try:
                    docs, errs = p["load"]([tp for tp, _ in tmp_paths])
 
                    # Restore display names in metadata
                    for doc in docs:
                        for tmp_path, orig_name in tmp_paths:
                            if doc.metadata.get("source", "").startswith(tmp_path):
                                doc.metadata["source"] = orig_name
 
                    n_chunks = p["ingest"](docs)
                    st.session_state.ingested_file.extend(
                        [orig for _, orig in tmp_paths]
                    )
                    refresh_stats()
                    st.success(f"✅ {len(tmp_paths)} file(s) → {n_chunks} chunks stored")
                    if errs:
                        for e in errs:
                            st.warning(f"⚠️ {e}")
                except Exception as e:
                    st.error(f"Ingestion failed: {e}")
                finally:
                    for tp, _ in tmp_paths:
                        try: os.unlink(tp)
                        except: pass
 
    st.divider()
 
#  URL ingest 
    st.markdown("<div class='sec-label'>Fetch a web page</div>", unsafe_allow_html=True)
    url_val = st.text_input("URL", placeholder="https://…", label_visibility="collapsed")
    if st.button("🌐  Fetch & ingest URL"):
        if url_val.strip().startswith("http"):
            p = get_pipeline()
            with st.spinner("Fetching page…"):
                try:
                    docs, errs = p["load"]([url_val.strip()])
                    n_chunks   = p["ingest"](docs)
                    st.session_state.ingested_file.append(url_val.strip())
                    refresh_stats()
                    st.success(f"✅ Page ingested → {n_chunks} chunks")
                    if errs:
                        for e in errs: st.warning(f"⚠️ {e}")
                except Exception as e:
                    st.error(f"Failed: {e}")
        else:
            st.warning("Enter a valid http/https URL")
 
    st.divider()

#  Ingested sources list 
    if st.session_state.ingested_file:
        st.markdown("<div class='sec-label'>Knowledge base</div>", unsafe_allow_html=True)
        # Show last 10, most recent first
        for f in reversed(st.session_state.ingested_file[-10:]):
            label = short_name(f)
            st.markdown(
                f"<div style='margin:3px 0'><span class='src-badge'>📎 {label}</span></div>",
                unsafe_allow_html=True,
            )
        st.markdown("")
 
    st.divider()
 
#  Options 
    st.markdown("<div class='sec-label'>Options</div>", unsafe_allow_html=True)
    st.session_state.show_sources = st.toggle(
        "Show source passages", value=st.session_state.show_sources
    )
    st.session_state.top_k = st.slider(
        "Chunks retrieved per query", min_value=1, max_value=15,
        value=st.session_state.top_k
    )
 
    st.divider()
 
# Actions 
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🗑️  Clear chat"):
            st.session_state.messages = []
            st.rerun()
    with col_b:
        if st.button("💣  Wipe store"):
            with st.spinner("Wiping…"):
                try:
                    get_pipeline()["reset"]()
                    st.session_state.ingested_file = []
                    st.session_state.vector_count   = 0
                    st.session_state.messages       = []
                    st.rerun()
                except Exception as e:
                    st.error(f"Reset failed: {e}")
 
    st.markdown(
        "<div style='margin-top:20px;text-align:center;"
        "font-size:0.7rem;color:#21262d;line-height:1.6'>"
        "LangChain · ChromaDB · Ollama<br>fully local · no API costs</div>",
        unsafe_allow_html=True,
    )
 
 



# MAIN CHAT AREA

 
st.markdown(
    "<p class='page-title'>💬 Chat with your documents</p>"
    "<p class='page-sub'>Upload documents in the sidebar, then ask anything about them.</p>",
    unsafe_allow_html=True,
)
st.divider()
 
# Chat history 
if not st.session_state.messages:
    st.markdown(
        "<div class='empty-state'>"
        "<div class='icon'>🗂️</div>"
        "<strong style='color:#484f58'>No documents yet</strong>"
        "<p>Upload a PDF, text file, CSV, or paste a URL<br>in the sidebar to build your knowledge base.</p>"
        "</div>",
        unsafe_allow_html=True,
    )
else:
    for msg in st.session_state.messages:
        render_bubble(msg["role"], msg["content"], msg.get("sources"))
 
#  Input 
if prompt := st.chat_input("Ask a question about your documents…"):
 
    # Append + render user message immediately
    st.session_state.messages.append({"role": "user", "content": prompt})
    render_bubble("user", prompt)
 
    if st.session_state.vector_count == 0:
        reply = (
            "⚠️ Your knowledge base is empty. "
            "Please upload at least one document using the sidebar first."
        )
        st.session_state.messages.append({"role": "bot", "content": reply})
        render_bubble("bot", reply)
 
    else:
        with st.spinner("Searching documents and generating answer…"):
            try:
                result  = get_pipeline()["ask"](prompt, k=st.session_state.top_k)
                answer  = result["answer"]
                sources = result["sources"]
            except Exception as e:
                answer  = f"❌ Something went wrong: {e}"
                sources = []
 
        st.session_state.messages.append({
            "role":    "bot",
            "content": answer,
            "sources": sources,
        })
        render_bubble("bot", answer, sources)
        st.rerun()
 