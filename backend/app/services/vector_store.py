from pathlib import Path
from app.schemas.chunks import DocumentChunk
from app.services.embeddings import embed_texts

import chromadb

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CHROMA_PATH = PROJECT_ROOT / "data" / "chroma"

def get_collection():
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    collection = client.get_or_create_collection(
        name="document_chunks",
        embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}}
    )
    return collection

def store_chunks(document_id: str, chunks: list[DocumentChunk]) -> int:
    if len(chunks) == 0:
        return 0

    collection = get_collection()

    ids = [f"{document_id}:{chunk.chunk_index}" for chunk in chunks]
    texts = [chunk.text for chunk in chunks]
    embeddings = embed_texts(texts)
    metadatas = [{
        "document_id": document_id,
        "page_number": chunk.page_number,
        "chunk_index": chunk.chunk_index,
    } for chunk in chunks]

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return len(chunks)


if __name__ == "__main__":

    document_id = "aurora-test"

    chunks = [
        DocumentChunk(
            chunk_index=0,
            page_number=1,
            text="Das Projektbudget beträgt 48.500 Euro.",
        ),
        DocumentChunk(
            chunk_index=1,
            page_number=2,
            text="Der Support ist werktags erreichbar.",
        ),
    ]

    stored_count = store_chunks(document_id, chunks)
    print("Verarbeitete Chunks:", stored_count)
