from sentence_transformers import SentenceTransformer
from functools import lru_cache
from app.schemas.documents import DocumentPage
from app.services.chunking import chunk_pages

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_NAME, device="cpu")

def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    model = get_model()
    return model.encode(texts).tolist()

if __name__ == "__main__":

    pages = [
        DocumentPage(page_number=1, text="Das Projektbudget beträgt 48.500 Euro."),
        DocumentPage(page_number=2, text="Der Support ist werktags erreichbar."),
    ]

    chunks = chunk_pages(pages, 500, 50)
    texts = [chunk.text for chunk in chunks]

    embeddings = embed_texts(texts)

    print("Chunks:", len(chunks))
    print("Vektoren:", len(embeddings))
    print("Zahlen pro Vektor:", len(embeddings[0]))