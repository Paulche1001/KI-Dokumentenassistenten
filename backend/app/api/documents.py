from fastapi import APIRouter, HTTPException, UploadFile
from uuid import uuid4

from app.schemas.documents import IndexedDocument

from app.services.vector_store import store_chunks
from app.services.pdf import PDFExtractionError, extract_pdf

router = APIRouter(prefix="/api/documents", tags=["documents"])
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


@router.post("/extract", response_model=IndexedDocument)
def extract_document(file: UploadFile) -> IndexedDocument:
    """Extrahiert PDF-Text und speichert Chunks samt Embeddings und Quellenangaben."""
    try:
        filename = file.filename or ""
        if not filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=415, detail="Bitte lade eine PDF-Datei (.pdf) hoch.")

        # Ein Byte mehr lesen, damit wir eine Überschreitung erkennen.
        content = file.file.read(MAX_UPLOAD_BYTES + 1)
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Das PDF darf höchstens 10 MiB groß sein.")
        if not content:
            raise HTTPException(status_code=422, detail="Die hochgeladene Datei ist leer.")

        try:
            extraction = extract_pdf(content, filename)
        except PDFExtractionError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

        document_id = str(uuid4())
        stored_chunk_count = store_chunks(document_id, extraction.chunks)

        return IndexedDocument(
            **extraction.model_dump(),
            document_id=document_id,
            stored_chunk_count=stored_chunk_count,
        )
        
    finally:
        file.file.close()
