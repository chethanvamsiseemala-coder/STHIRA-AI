
import unittest
from types import SimpleNamespace
from unittest.mock import patch, Mock

from google.genai.errors import APIError

from app.ai import gemini_client


class TestGeminiRetryLogic(unittest.TestCase):

    @patch("app.ai.gemini_client.time.sleep")
    def test_429_retries_and_recovers(self, mock_sleep):
        operation = Mock(
            side_effect=[
                APIError(429, {"message": "Rate limited"}),
                "SUCCESS",
            ]
        )

        result = gemini_client._call_with_retries(operation)

        self.assertEqual(result, "SUCCESS")
        self.assertEqual(operation.call_count, 2)
        self.assertEqual(mock_sleep.call_count, 1)

    @patch("app.ai.gemini_client.time.sleep")
    def test_503_retries_and_recovers(self, mock_sleep):
        operation = Mock(
            side_effect=[
                APIError(503, {"message": "Service unavailable"}),
                "SUCCESS",
            ]
        )

        result = gemini_client._call_with_retries(operation)

        self.assertEqual(result, "SUCCESS")
        self.assertEqual(operation.call_count, 2)
        self.assertEqual(mock_sleep.call_count, 1)

    @patch("app.ai.gemini_client.time.sleep")
    def test_retry_stops_after_three_attempts(self, mock_sleep):
        operation = Mock(
            side_effect=[
                APIError(503, {"message": "Unavailable"}),
                APIError(503, {"message": "Unavailable"}),
                APIError(503, {"message": "Unavailable"}),
            ]
        )

        with self.assertRaises(APIError):
            gemini_client._call_with_retries(operation)

        self.assertEqual(operation.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    @patch("app.ai.gemini_client.time.sleep")
    def test_permanent_error_is_not_retried(self, mock_sleep):
        operation = Mock(
            side_effect=APIError(400, {"message": "Bad request"})
        )

        with self.assertRaises(APIError):
            gemini_client._call_with_retries(operation)

        self.assertEqual(operation.call_count, 1)
        mock_sleep.assert_not_called()


class TestEmbeddingValidation(unittest.TestCase):

    def test_valid_768_dimension_vector(self):
        vector = [0.25] * 768

        result = gemini_client._validate_embedding(vector)

        self.assertEqual(len(result), 768)
        self.assertTrue(all(isinstance(x, float) for x in result))

    def test_rejects_wrong_dimensions(self):
        with self.assertRaises(RuntimeError):
            gemini_client._validate_embedding([0.25] * 767)

    def test_rejects_nan(self):
        vector = [0.25] * 768
        vector[10] = float("nan")

        with self.assertRaises(RuntimeError):
            gemini_client._validate_embedding(vector)

    def test_rejects_infinity(self):
        vector = [0.25] * 768
        vector[10] = float("inf")

        with self.assertRaises(RuntimeError):
            gemini_client._validate_embedding(vector)

    def test_rejects_zero_vector(self):
        with self.assertRaises(RuntimeError):
            gemini_client._validate_embedding([0.0] * 768)

    def test_rejects_boolean_values(self):
        vector = [0.25] * 768
        vector[10] = True

        with self.assertRaises(RuntimeError):
            gemini_client._validate_embedding(vector)


class TestBatchEmbeddingOrder(unittest.TestCase):

    @patch("app.ai.gemini_client._select_embedding_model")
    def test_batch_preserves_response_order(self, mock_model):
        mock_model.return_value = "models/gemini-embedding-001"

        vector_a = [0.1] * 768
        vector_b = [0.2] * 768
        vector_c = [0.3] * 768

        response = SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=vector_a),
                SimpleNamespace(values=vector_b),
                SimpleNamespace(values=vector_c),
            ]
        )

        with patch.object(
            gemini_client.client.models,
            "embed_content",
            return_value=response,
        ):
            result = gemini_client.generate_embeddings(
                ["INPUT A", "INPUT B", "INPUT C"]
            )

        self.assertEqual(len(result), 3)
        self.assertEqual(result[0], vector_a)
        self.assertEqual(result[1], vector_b)
        self.assertEqual(result[2], vector_c)


if __name__ == "__main__":
    unittest.main()
