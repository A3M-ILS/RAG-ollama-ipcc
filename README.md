# 🌍 ClimateIQ — RAG Application over IPCC AR6 Reports

> A fully local Retrieval-Augmented Generation (RAG) application that answers climate science questions grounded in official IPCC AR6 documents.  
> Built with **Ollama** (local LLMs) · **LangChain** (RAG pipeline) · **Chroma** (vector DB) · **FastAPI** (backend) · **Streamlit** (frontend)

---

## Architecture

```
PDFs → ingest.py → chunks/ → embeddings.py → vectordb/
                                                   ↓
                                 app.py (FastAPI RAG API)
                                                   ↓
                            ui_streamlit.py (Streamlit Frontend)
```

**Components:**
- **Ingest pipeline:** PyPDFLoader → RecursiveCharacterTextSplitter → JSON chunks
- **Embeddings:** `nomic-embed-text` via Ollama (local, GPU-accelerated)
- **Vector DB:** Chroma (persisted locally)
- **LLM:** `llama3.2:3b` via Ollama
- **RAG Chain:** LangChain LCEL (retriever | prompt | LLM | parser)
- **API:** FastAPI with `/ask` and `/health` endpoints
- **Frontend:** Streamlit with dark theme, clickable sources, and source text preview

---

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed and running
- Git
- 16 GB RAM recommended (8 GB VRAM GPU optional but recommended)

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/rag-ollama-ipcc.git
cd rag-ollama-ipcc
```

### 2. Pull Ollama models
```bash
ollama pull nomic-embed-text
ollama pull llama3.2:3b
ollama serve
```

### 3. Create Python virtual environment
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Download IPCC PDFs
Place the following PDFs in a `data/` folder (create it first):

| File | URL |
|------|-----|
| `WGI_SPM.pdf` | https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_SPM.pdf |
| `AR6_SYR_SPM.pdf` | https://www.ipcc.ch/report/ar6/syr/downloads/report/IPCC_AR6_SYR_SPM.pdf |
| `AR6_SYR_Full.pdf` | https://www.ipcc.ch/report/ar6/syr/downloads/report/IPCC_AR6_SYR_FullVolume.pdf |

---

## Run

Run each step in order. Steps 1 and 2 only need to be run once.

### Step 1 — Ingest PDFs into chunks
```bash
python ingest.py
```
Output: `chunks/` folder with JSON files (~1,234 chunks total)

### Step 2 — Generate embeddings and build vector DB
```bash
python embeddings.py
```
Output: `vectordb/` folder with persisted Chroma DB

### Step 3 — Start the FastAPI backend
```bash
# Terminal 1
uvicorn app:app --reload --port 8000
```
API available at: http://127.0.0.1:8000  
Interactive docs: http://127.0.0.1:8000/docs

### Step 4 — Start the Streamlit frontend
```bash
# Terminal 2
streamlit run ui_streamlit.py
```
App available at: http://localhost:8501

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API status |
| `GET` | `/health` | Health check + vector count |
| `POST` | `/ask` | Submit a question |

**Example `/ask` request:**
```json
{
  "question": "What are the main causes of global warming?"
}
```

**Example response:**
```json
{
  "answer": "Human activities, principally through emissions of greenhouse gases, have unequivocally caused global warming...",
  "sources": [
    { "source": "data\\AR6_SYR_Full.pdf", "page": 57 },
    { "source": "data\\AR6_SYR_SPM.pdf", "page": 9 }
  ]
}
```

---

## Project Structure

```
rag-ollama-ipcc/
├── data/                  # IPCC PDFs (not tracked by git — add manually)
├── chunks/                # Auto-generated JSON chunks (not tracked)
├── vectordb/              # Auto-generated Chroma DB (not tracked)
├── ingest.py              # PDF extraction and chunking
├── embeddings.py          # Embedding generation and vector DB creation
├── app.py                 # FastAPI RAG backend
├── ui_streamlit.py        # Streamlit frontend
├── requirements.txt       # Python dependencies
└── README.md
```

---

## Design Choices

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Chunk size | 1,000 chars | Fits LLM context while preserving semantic units |
| Chunk overlap | 200 chars | Prevents information loss at chunk boundaries |
| Embedding model | `nomic-embed-text` | Best-in-class open-source embeddings, runs locally |
| LLM | `llama3.2:3b` | Fits in 8GB VRAM, sufficient for synthesis tasks |
| Retriever k | 4 | Balances context richness vs. prompt length |
| Vector DB | Chroma | Simple setup, persistent, no external server needed |

---

## Dependencies

See `requirements.txt`. Key packages:

```
langchain
langchain-core
langchain-community
langchain-ollama
langchain-chroma
langchain-text-splitters
chromadb
pypdf
fastapi
uvicorn[standard]
streamlit
requests
tiktoken
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Make sure `.venv` is activated and run `pip install -r requirements.txt` |
| `ollama: command not found` | Install Ollama from https://ollama.com |
| `ConnectionError` on `/ask` | Make sure `uvicorn` is running in a separate terminal |
| Model too slow | Use `llama3.2:3b` instead of larger models |
| `chromadb` import error | Run `pip install chromadb langchain-chroma` |

---

## License

This project is for educational purposes. IPCC reports are used under their open access policy.
