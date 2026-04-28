# embeddings.py
import os
import json
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document


def load_chunks(chunks_dir="chunks"):
    """Load all chunk JSON files and return a list of Documents."""
    documents = []
    for fn in os.listdir(chunks_dir):
        if not fn.endswith(".json"):
            continue
        fp = os.path.join(chunks_dir, fn)
        with open(fp, "r", encoding="utf-8") as f:
            items = json.load(f)
        for it in items:
            documents.append(
                Document(
                    page_content=it["page_content"],
                    metadata=it.get("metadata", {})
                )
            )
    print(f"📦 Total chunks loaded: {len(documents)}")
    return documents


def embed_and_store(chunks_dir="chunks", persist_directory="vectordb"):
    """Embed all chunks and persist to Chroma vector DB."""
    documents = load_chunks(chunks_dir)

    print("🔢 Loading embedding model (nomic-embed-text)...")
    embedder = OllamaEmbeddings(model="nomic-embed-text")

    print("⚙️  Embedding chunks and storing in Chroma...")
    print("   ⏳ This may take a few minutes for 1200+ chunks — your GPU will handle it!")

    vectordb = Chroma.from_documents(
        documents=documents,
        embedding=embedder,
        persist_directory=persist_directory
    )

    print(f"✅ Vector DB persisted to '{persist_directory}/'")
    print(f"🎉 Done! {vectordb._collection.count()} vectors stored.")
    return vectordb


if __name__ == "__main__":
    embed_and_store()