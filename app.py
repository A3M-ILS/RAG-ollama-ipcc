# app.py
from fastapi import FastAPI
from pydantic import BaseModel
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

app = FastAPI(title="RAG IPCC API")

# ── Vector DB & Retriever ──────────────────────────────────────────────────
print("📂 Loading vector DB...")
embedding_fn = OllamaEmbeddings(model="nomic-embed-text")
vectordb = Chroma(
    persist_directory="vectordb",
    embedding_function=embedding_fn
)
retriever = vectordb.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 4}
)
print("✅ Vector DB loaded!")

# ── LLM ───────────────────────────────────────────────────────────────────
print("🤖 Loading LLM (llama3.2:3b)...")
llm = ChatOllama(model="llama3.2:3b", temperature=0.0)
print("✅ LLM ready!")

# ── Prompt ────────────────────────────────────────────────────────────────
prompt = PromptTemplate.from_template("""
You are a climate science assistant with expertise in IPCC reports.
Use ONLY the context below to answer the question.
If the answer is not in the context, say "I don't have enough information in the provided documents to answer this."
Be concise, accurate, and cite specific details from the context when possible.

Context:
{context}

Question: {question}

Answer:
""")

# ── RAG Chain (modern LCEL style) ─────────────────────────────────────────
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

rag_chain = (
    {
        "context": retriever | format_docs,
        "question": RunnablePassthrough()
    }
    | prompt
    | llm
    | StrOutputParser()
)

# ── Request Model ─────────────────────────────────────────────────────────
class QueryIn(BaseModel):
    question: str

# ── Endpoints ─────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "running", "message": "RAG IPCC API is live!"}


@app.post("/ask")
def ask(q: QueryIn):
    print(f"\n❓ Question: {q.question}")

    # Get answer
    answer = rag_chain.invoke(q.question)

    # Get sources separately
    source_docs = retriever.invoke(q.question)
    sources = [
        {
            "source": doc.metadata.get("source", "unknown"),
            "page": doc.metadata.get("page", "?"),
        }
        for doc in source_docs
    ]

    print("✅ Answer generated")
    return {
        "answer": answer,
        "sources": sources
    }


@app.get("/health")
def health():
    return {"status": "ok", "chunks_in_db": vectordb._collection.count()}