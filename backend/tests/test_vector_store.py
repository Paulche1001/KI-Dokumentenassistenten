import unittest
from unittest.mock import patch

from app.schemas.chunks import DocumentChunk
from app.services.vector_store import store_chunks


class VectorStoreTests(unittest.TestCase):
    def test_empty_chunks_skip_database_and_embeddings(self):
        with (
            patch("app.services.vector_store.get_collection") as mocked_collection,
            patch("app.services.vector_store.embed_texts") as mocked_embed,
        ):
            self.assertEqual(store_chunks("test-document", []), 0)
            mocked_collection.assert_not_called()
            mocked_embed.assert_not_called()

    def test_stores_chunk_with_source_metadata(self):
        chunks = [
            DocumentChunk(
                chunk_index=0,
                page_number=3,
                text="Das Budget beträgt 48.500 Euro.",
            )
        ]
        vectors = [[0.1, 0.2]]

        with (
            patch("app.services.vector_store.get_collection") as mocked_collection,
            patch("app.services.vector_store.embed_texts") as mocked_embed,
        ):
            mocked_embed.return_value = vectors
            self.assertEqual(store_chunks("aurora", chunks), 1)
            mocked_embed.assert_called_once_with(["Das Budget beträgt 48.500 Euro."])
            mocked_collection.return_value.upsert.assert_called_once_with(
                ids=["aurora:0"],
                documents=["Das Budget beträgt 48.500 Euro."],
                embeddings=vectors,
                metadatas=[
                    {"document_id": "aurora", "page_number": 3, "chunk_index": 0}
                ],
            )