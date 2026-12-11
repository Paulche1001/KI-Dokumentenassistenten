import unittest
from unittest.mock import patch

from app.services.embeddings import embed_texts

class EmbeddingsTests(unittest.TestCase): 

    def test_empty_input_returns_empty_list(self):
        texts = []
        self.assertEqual(embed_texts(texts), [])

    def test_empty_input_does_not_load_model(self):
        with patch("app.services.embeddings.get_model") as mocked_get_model:
            embed_texts([])
            mocked_get_model.assert_not_called()

    def test_encodes_texts_and_returns_lists(self):
        texts = ["Hallo", "Welt"]
        expected = [[0.1, 0.2], [0.3, 0.4]]

        with patch("app.services.embeddings.get_model") as mocked_get_model:
            mocked_model = mocked_get_model.return_value
            mocked_model.encode.return_value.tolist.return_value = expected

            self.assertEqual(embed_texts(texts), expected)
            mocked_model.encode.assert_called_once_with(texts)
