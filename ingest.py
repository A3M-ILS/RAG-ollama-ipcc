# ingest.py
import os
import glob
import json
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter



def load_and_split(pdf_path, chunk_size=1000, chunk_overlap=200):
    """Load a PDF and split it into chunks."""
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""]
    )
    split_docs = splitter.split_documents(docs)
    return split_docs


def main():
    os.makedirs("chunks", exist_ok=True)
    pdf_files = glob.glob("data/*.pdf")
    
    if not pdf_files:
        print("❌ No PDFs found in data/ folder!")
        return

    for p in pdf_files:
        print(f"📄 Processing: {p}")
        docs = load_and_split(p)
        print(f"   → {len(docs)} chunks created")

        out = [
            {
                "page_content": d.page_content,
                "metadata": d.metadata
            }
            for d in docs
        ]

        fn = os.path.join("chunks", os.path.basename(p) + ".json")
        with open(fn, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"   ✅ Saved to {fn}")

    print("\n🎉 Ingestion complete!")


if __name__ == "__main__":
    main()