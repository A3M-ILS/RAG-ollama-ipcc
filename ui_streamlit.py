# ui_streamlit.py
import streamlit as st
import requests
import json
import os

st.set_page_config(
    page_title="ClimateIQ — IPCC Research Assistant",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"] {
    background: #0c1017 !important;
    color: #e8eaf0 !important;
    font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stSidebar"] {
    background: #111720 !important;
    border-right: 1px solid #1e2a3a !important;
}
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }

.hero {
    text-align: center;
    padding: 3rem 1rem 2rem;
    position: relative;
}
.hero::before {
    content: '';
    position: absolute;
    top: 0; left: 50%;
    transform: translateX(-50%);
    width: 600px; height: 300px;
    background: radial-gradient(ellipse at center, rgba(34,197,155,0.08) 0%, transparent 70%);
    pointer-events: none;
}
.hero-eyebrow {
    font-size: 0.7rem; font-weight: 600;
    letter-spacing: 0.25em; text-transform: uppercase;
    color: #22c59b; margin-bottom: 1rem;
}
.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: clamp(2.2rem, 5vw, 3.5rem);
    font-weight: 400; color: #f0f4f8;
    line-height: 1.15; margin: 0 0 0.5rem;
}
.hero-title em { font-style: italic; color: #22c59b; }
.hero-sub { font-size: 0.95rem; color: #6b7a8d; font-weight: 300; }

.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #1e2a3a 30%, #22c59b44 50%, #1e2a3a 70%, transparent);
    margin: 1.5rem 0;
}

[data-testid="stTextArea"] textarea {
    background: #111720 !important;
    border: 1px solid #1e2a3a !important;
    border-radius: 12px !important;
    color: #e8eaf0 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
    padding: 1rem !important;
    transition: border-color 0.2s ease !important;
    resize: none !important;
}
[data-testid="stTextArea"] textarea:focus {
    border-color: #22c59b !important;
    box-shadow: 0 0 0 3px rgba(34,197,155,0.1) !important;
    outline: none !important;
}
[data-testid="stTextArea"] label {
    color: #8a96a8 !important; font-size: 0.8rem !important;
    font-weight: 500 !important; letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
}

[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #22c59b, #1aa882) !important;
    color: #0c1017 !important; border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important; font-size: 0.9rem !important;
    letter-spacing: 0.05em !important;
    padding: 0.65rem 2rem !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}
[data-testid="stButton"] > button:hover {
    background: linear-gradient(135deg, #2dd4aa, #22c59b) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 25px rgba(34,197,155,0.25) !important;
}

.answer-card {
    background: #111720; border: 1px solid #1e2a3a;
    border-left: 3px solid #22c59b; border-radius: 14px;
    padding: 1.75rem 2rem; margin: 1.5rem 0 1rem;
}
.answer-label {
    font-size: 0.7rem; font-weight: 600;
    letter-spacing: 0.2em; text-transform: uppercase;
    color: #22c59b; margin-bottom: 0.85rem;
}
.answer-text {
    font-size: 1rem; line-height: 1.8;
    color: #d0d8e4; font-weight: 300;
}
.sources-label {
    font-size: 0.7rem; font-weight: 600;
    letter-spacing: 0.2em; text-transform: uppercase;
    color: #6b7a8d; margin: 1.5rem 0 0.75rem;
}
.source-detail {
    background: #0e1520; border: 1px solid #1e2a3a;
    border-radius: 14px; padding: 1.5rem; margin-top: 1rem;
}
.source-detail-title { font-weight: 600; color: #e8eaf0; font-size: 0.9rem; }
.source-detail-meta { font-size: 0.78rem; color: #6b7a8d; }

[data-testid="stExpander"] {
    background: #0e1520 !important;
    border: 1px solid #1e2a3a !important;
    border-radius: 12px !important;
}

.sidebar-title {
    font-size: 0.68rem; font-weight: 600;
    letter-spacing: 0.2em; text-transform: uppercase;
    color: #22c59b; margin-bottom: 0.75rem;
    display: block;
}
.doc-item {
    display: flex; align-items: flex-start; gap: 0.6rem;
    padding: 0.6rem 0; border-bottom: 1px solid #1a2332;
    font-size: 0.82rem; color: #8a96a8; line-height: 1.4;
}
.stat-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 0.5rem 0; border-bottom: 1px solid #1a2332; font-size: 0.82rem;
}
.stat-label { color: #6b7a8d; }
.stat-value { color: #22c59b; font-weight: 600; }
.status-dot {
    display: inline-block; width: 7px; height: 7px;
    border-radius: 50%; background: #22c59b;
    box-shadow: 0 0 6px #22c59b; margin-right: 6px;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; } 50% { opacity: 0.4; }
}
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────
for key, default in {
    "selected_source": None,
    "last_answer": None,
    "last_sources": [],
    "pending_question": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ── Helper: run query ─────────────────────────────────────────────────────
def run_query(q: str):
    st.session_state.selected_source = None
    with st.spinner("Searching documents and generating answer..."):
        try:
            resp = requests.post(
                "http://127.0.0.1:8000/ask",
                json={"question": q},
                timeout=120
            )
            if resp.ok:
                data = resp.json()
                st.session_state.last_answer = data["answer"]
                seen, unique = set(), []
                for s in data.get("sources", []):
                    k = (s["source"], s["page"])
                    if k not in seen:
                        seen.add(k)
                        unique.append(s)
                st.session_state.last_sources = unique
            else:
                st.error(f"API error {resp.status_code}: {resp.text}")
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend. Make sure uvicorn is running on port 8000.")
        except requests.exceptions.Timeout:
            st.error("⏳ Request timed out. Try a shorter question.")


# ── Sidebar ───────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:1.5rem 0 1rem'>
        <div style='font-family:DM Serif Display,serif;font-size:1.4rem;color:#f0f4f8'>
            Climate<span style='color:#22c59b'>IQ</span>
        </div>
        <div style='font-size:0.72rem;color:#6b7a8d;letter-spacing:0.1em;margin-top:2px'>
            IPCC AR6 Research Assistant
        </div>
    </div>
    <div class='divider'></div>
    """, unsafe_allow_html=True)

    try:
        r = requests.get("http://127.0.0.1:8000/health", timeout=3)
        if r.ok:
            info = r.json()
            st.markdown(f"""
            <div style='margin-bottom:1.5rem'>
                <span class='sidebar-title'>System Status</span>
                <div class='stat-row'>
                    <span class='stat-label'><span class='status-dot'></span>API</span>
                    <span class='stat-value'>Online</span>
                </div>
                <div class='stat-row'>
                    <span class='stat-label'>Vectors indexed</span>
                    <span class='stat-value'>{info['chunks_in_db']:,}</span>
                </div>
                <div class='stat-row'>
                    <span class='stat-label'>LLM</span>
                    <span class='stat-value'>llama3.2:3b</span>
                </div>
                <div class='stat-row'>
                    <span class='stat-label'>Embeddings</span>
                    <span class='stat-value'>nomic-embed</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    except Exception:
        st.markdown("""
        <div class='stat-row'>
            <span class='stat-label'>
                <span style='display:inline-block;width:7px;height:7px;border-radius:50%;
                background:#ef4444;margin-right:6px'></span>API
            </span>
            <span style='color:#ef4444;font-weight:600;font-size:0.82rem'>Offline</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div style='margin-bottom:1.5rem'>
        <span class='sidebar-title'>Knowledge Base</span>
        <div class='doc-item'><span style='color:#22c59b'>📄</span>
            <span>WGI Summary for Policymakers<br>
            <span style='color:#3d4f63;font-size:0.75rem'>Physical Science Basis</span></span>
        </div>
        <div class='doc-item'><span style='color:#22c59b'>📄</span>
            <span>AR6 Synthesis Report — Full Volume<br>
            <span style='color:#3d4f63;font-size:0.75rem'>Climate Change 2023</span></span>
        </div>
        <div class='doc-item'><span style='color:#22c59b'>📄</span>
            <span>AR6 SYR — Summary for Policymakers<br>
            <span style='color:#3d4f63;font-size:0.75rem'>High-level overview</span></span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    # Example questions — set pending_question, query fires in main area
    st.markdown("<span class='sidebar-title'>Example Questions</span>", unsafe_allow_html=True)
    examples = [
        "What are the main causes of global warming?",
        "What temperature rise is projected by 2100?",
        "How does climate change affect sea levels?",
        "What mitigation strategies does IPCC recommend?",
        "What are tipping points in the climate system?",
    ]
    for ex in examples:
        if st.button(ex, key=f"ex_{ex[:30]}"):
            st.session_state.pending_question = ex


# ── Main Content ──────────────────────────────────────────────────────────
st.markdown("""
<div class='hero'>
    <div class='hero-eyebrow'>🌍 AI-Powered Climate Research</div>
    <h1 class='hero-title'>Ask the <em>IPCC Reports</em><br>anything.</h1>
    <p class='hero-sub'>Grounded answers from 1,234 indexed passages across 3 official AR6 documents.</p>
</div>
<div class='divider'></div>
""", unsafe_allow_html=True)

# ── If an example was clicked, fire immediately ───────────────────────────
if st.session_state.pending_question:
    active_question = st.session_state.pending_question
    st.session_state.pending_question = None
    run_query(active_question)

# ── Manual input ──────────────────────────────────────────────────────────
col_input, col_btn = st.columns([5, 1])
with col_input:
    question = st.text_area(
        "YOUR QUESTION",
        placeholder="e.g. What are the projected impacts of 2°C warming on ecosystems?",
        height=90,
        label_visibility="visible",
    )
with col_btn:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    ask_btn = st.button("Ask →", use_container_width=True)

if ask_btn:
    if question.strip():
        run_query(question.strip())
    else:
        st.warning("⚠️ Please enter a question first.")

# ── Answer ────────────────────────────────────────────────────────────────
if st.session_state.last_answer:
    st.markdown(f"""
    <div class='answer-card'>
        <div class='answer-label'>Answer</div>
        <div class='answer-text'>{st.session_state.last_answer}</div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.last_sources:
        st.markdown("<div class='sources-label'>📚 Sources — click to inspect</div>",
                    unsafe_allow_html=True)

        cols = st.columns(min(len(st.session_state.last_sources), 4))
        for i, src in enumerate(st.session_state.last_sources):
            doc_name = src["source"].split("\\")[-1].replace(".pdf", "").replace("_", " ")
            with cols[i % len(cols)]:
                if st.button(f"📄 {doc_name}  •  p.{src['page']}",
                             key=f"src_{i}", use_container_width=True):
                    st.session_state.selected_source = (
                        None if st.session_state.selected_source == i else i
                    )

        # Source detail panel
        if st.session_state.selected_source is not None:
            idx = st.session_state.selected_source
            src = st.session_state.last_sources[idx]
            doc_name = src["source"].split("\\")[-1]
            page = src["page"]

            st.markdown(f"""
            <div class='source-detail'>
                <div style='display:flex;align-items:center;gap:0.75rem;
                            margin-bottom:1rem;padding-bottom:0.75rem;
                            border-bottom:1px solid #1e2a3a'>
                    <span style='font-size:1.4rem'>📄</span>
                    <div>
                        <div class='source-detail-title'>{doc_name}</div>
                        <div class='source-detail-meta'>
                            Page {page} &nbsp;·&nbsp; IPCC AR6 Official Document
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            chunk_file = f"chunks/{doc_name}.json"
            chunk_text = None
            if os.path.exists(chunk_file):
                with open(chunk_file, "r", encoding="utf-8") as f:
                    chunks = json.load(f)
                matching = [
                    c["page_content"] for c in chunks
                    if c.get("metadata", {}).get("page") == page
                ]
                if matching:
                    chunk_text = "\n\n---\n\n".join(matching)

            if chunk_text:
                with st.expander(f"📖 Extracted text from page {page}", expanded=True):
                    st.markdown(f"""
                    <div style='font-size:0.88rem;line-height:1.8;color:#9aa8b8;
                    font-family:DM Sans,sans-serif;white-space:pre-wrap'>{chunk_text}</div>
                    """, unsafe_allow_html=True)
            else:
                st.info(f"Open **{doc_name}** and go to **page {page}** to read the source passage.")

            st.markdown(f"""
            <div style='margin-top:0.75rem;font-size:0.78rem;color:#3d4f63'>
                📁 Full path: <code style='color:#22c59b88'>{src['source']}</code>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align:center;font-size:0.75rem;color:#2d3a4a;padding:0.5rem 0 1.5rem'>
        Answers grounded in IPCC AR6 documents only · Not a substitute for reading official reports
    </div>
    """, unsafe_allow_html=True)
