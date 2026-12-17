
import io
import json
import unittest
from unittest.mock import patch

import pymupdf as fitz

from app.documents.ocr_processor import (
    extract_image_text,
    extract_scanned_pdf,
)
from app.documents.document_pipeline import process_document
from app.rag.answer_generator import (
    generate_grounded_answer,
    _validate_chunks,
    _validate_citations,
)
from app.ai.general_assistant import (
    answer_general_query,
    _validate_knowledge_chunks,
    _validate_knowledge_citations,
)


def create_digital_pdf():
    document = fitz.open()
    page = document.new_page()
    page.insert_text(
        (50, 50),
        "PROPERTY SALE DEED\n"
        "Owner Name: Ravi Kumar\n"
        "Survey Number: 123/4\n"
        "Village: Test Village"
    )
    data = document.tobytes()
    document.close()
    return data


def create_scanned_pdf():
    image = fitz.open()
    page = image.new_page(width=300, height=150)
    page.insert_text(
        (20, 40),
        "STHIRA AI OCR TEST\n"
        "Owner Name: Ravi Kumar"
    )
    png_bytes = page.get_pixmap().tobytes("png")
    image.close()

    document = fitz.open()
    page = document.new_page(width=300, height=150)
    page.insert_image(page.rect, stream=png_bytes)
    data = document.tobytes()
    document.close()
    return data


def create_mixed_pdf():
    document = fitz.open()

    digital_page = document.new_page()
    digital_page.insert_text(
        (50, 50),
        "PROPERTY DOCUMENT\n"
        "Survey Number: 456/7"
    )

    image = fitz.open()
    image_page = image.new_page(width=300, height=150)
    image_page.insert_text(
        (20, 40),
        "SCANNED PAGE\n"
        "Village: Sample Village"
    )
    png_bytes = image_page.get_pixmap().tobytes("png")
    image.close()

    scanned_page = document.new_page(width=300, height=150)
    scanned_page.insert_image(scanned_page.rect, stream=png_bytes)

    data = document.tobytes()
    document.close()
    return data


class TestPriyaRound3(unittest.TestCase):

    def test_01_scanned_image_extraction(self):
        image = fitz.open()
        page = image.new_page(width=300, height=150)
        page.insert_text((20, 40), "STHIRA OCR TEST")
        image_bytes = page.get_pixmap().tobytes("png")
        image.close()

        with patch(
            "app.documents.ocr_processor.client.models.generate_content"
        ) as mock_generate:
            mock_generate.return_value.text = "STHIRA OCR TEST"

            result = extract_image_text(
                image_bytes,
                "image/png"
            )

        self.assertIn("STHIRA OCR TEST", result)
        mock_generate.assert_called_once()

    def test_02_scanned_pdf_extraction(self):
        pdf_bytes = create_scanned_pdf()

        with patch(
            "app.documents.ocr_processor.extract_image_text",
            return_value="STHIRA AI OCR TEST\nOwner Name: Ravi Kumar",
        ):
            result = extract_scanned_pdf(pdf_bytes)

        self.assertEqual(result["page_count"], 1)
        self.assertTrue(result["ocr_used"])
        self.assertIn("Ravi Kumar", result["full_text"])

    def test_03_mixed_digital_scanned_pdf(self):
        pdf_bytes = create_mixed_pdf()

        with patch(
            "app.documents.ocr_processor.extract_image_text",
            return_value="SCANNED PAGE\nVillage: Sample Village",
        ) as mock_ocr:
            result = extract_scanned_pdf(pdf_bytes)

        self.assertEqual(result["page_count"], 2)
        self.assertTrue(result["ocr_used"])
        self.assertIn("Survey Number: 456/7", result["pages"][0]["text"])
        self.assertIn("Sample Village", result["pages"][1]["text"])
        mock_ocr.assert_called_once()

    def test_04_unreadable_image(self):
        with patch(
            "app.documents.ocr_processor.client.models.generate_content"
        ) as mock_generate:
            mock_generate.return_value.text = ""

            with self.assertRaises(RuntimeError):
                extract_image_text(b"not-real-image", "image/png")

    def test_05_english_ocr_response(self):
        image_bytes = b"synthetic-image"

        with patch(
            "app.documents.ocr_processor._validate_image"
        ), patch(
            "app.documents.ocr_processor.client.models.generate_content"
        ) as mock_generate:
            mock_generate.return_value.text = (
                "Owner Name: Ravi Kumar"
            )

            result = extract_image_text(
                image_bytes,
                "image/png"
            )

        self.assertIn("Ravi Kumar", result)

    def test_06_telugu_ocr_prompt_support(self):
        image_bytes = b"synthetic-image"

        with patch(
            "app.documents.ocr_processor._validate_image"
        ), patch(
            "app.documents.ocr_processor.client.models.generate_content"
        ) as mock_generate:
            mock_generate.return_value.text = "యజమాని పేరు: రవి కుమార్"

            result = extract_image_text(
                image_bytes,
                "image/png"
            )

        self.assertIn("రవి కుమార్", result)

    def test_07_grounded_answer_and_citation(self):
        chunks = [{
            "chunk_id": "C1",
            "document_id": "D1",
            "page_number": 1,
            "content": "Owner Name: Ravi Kumar",
        }]

        response = """
        {
            "answer": "The document states Ravi Kumar as the owner name.",
            "citations": [{
                "chunk_id": "C1",
                "document_id": "D1",
                "page_number": 1,
                "quote": "Owner Name: Ravi Kumar"
            }],
            "insufficient_evidence": false,
            "limitations": []
        }
        """

        with patch(
            "app.rag.answer_generator.generate_text",
            return_value=response,
        ):
            result = generate_grounded_answer(
                "What owner name is written?",
                chunks,
            )

        self.assertEqual(len(result["citations"]), 1)
        self.assertFalse(result["insufficient_evidence"])

    def test_08_missing_document_evidence(self):
        result = generate_grounded_answer(
            "Who legally owns this property?",
            [],
        )

        self.assertTrue(result["insufficient_evidence"])
        self.assertEqual(result["citations"], [])

    def test_09_document_citation_accuracy(self):
        chunks = _validate_chunks([{
            "chunk_id": "C1",
            "document_id": "D1",
            "page_number": 2,
            "content": "Survey Number: 123/4",
        }])

        citations = _validate_citations([{
            "chunk_id": "C1",
            "document_id": "D1",
            "page_number": 2,
            "quote": "Survey Number: 123/4",
        }], chunks)

        self.assertEqual(len(citations), 1)
        self.assertEqual(citations[0]["page_number"], 2)

    def test_10_invalid_document_citation_rejected(self):
        chunks = _validate_chunks([{
            "chunk_id": "C1",
            "document_id": "D1",
            "page_number": 2,
            "content": "Survey Number: 123/4",
        }])

        citations = _validate_citations([
            {
                "chunk_id": "FAKE",
                "document_id": "D1",
                "page_number": 2,
                "quote": "Survey Number: 123/4",
            },
            {
                "chunk_id": "C1",
                "document_id": "D1",
                "page_number": 9,
                "quote": "Survey Number: 123/4",
            },
            {
                "chunk_id": "C1",
                "document_id": "D1",
                "page_number": 2,
                "quote": "Owner Name: Ravi",
            },
        ], chunks)

        self.assertEqual(citations, [])

    def test_11_unrelated_general_query(self):
        result = answer_general_query(
            "Explain binary search in Java",
            [],
        )

        self.assertFalse(result["is_property_related"])
        self.assertEqual(result["citations"], [])

    def test_12_general_query_follow_up(self):
        chunks = [{
            "chunk_id": "K1",
            "content": (
                "An Encumbrance Certificate records "
                "registered transactions relating to a property."
            ),
            "source": "Synthetic test knowledge",
            "jurisdiction": "Andhra Pradesh",
            "category": "EC",
        }]

        response = """
        {
            "answer": "An EC records registered property transactions.",
            "citations": [{
                "chunk_id": "K1",
                "quote": "An Encumbrance Certificate records registered transactions relating to a property."
            }],
            "limitations": []
        }
        """

        history = [
            {"role": "user", "content": "What is an EC?"},
            {"role": "assistant", "content": "It records registered transactions."},
        ]

        with patch(
            "app.ai.general_assistant.generate_text",
            return_value=response,
        ):
            result = answer_general_query(
                "Why is it useful?",
                chunks,
                conversation_history=history,
            )

        self.assertTrue(result["is_property_related"])
        self.assertEqual(len(result["citations"]), 1)

    def test_13_general_knowledge_citation_validation(self):
        chunks = _validate_knowledge_chunks([{
            "chunk_id": "K1",
            "content": "An EC records registered transactions.",
            "source": "Synthetic guide",
        }])

        valid = _validate_knowledge_citations([{
            "chunk_id": "K1",
            "quote": "An EC records registered transactions.",
        }], chunks)

        invalid = _validate_knowledge_citations([{
            "chunk_id": "K1",
            "quote": "An EC guarantees ownership.",
        }], chunks)

        self.assertEqual(len(valid), 1)
        self.assertEqual(invalid, [])

    def test_14_general_assistant_blocks_unsafe_conclusions(self):
        chunks = [{
            "chunk_id": "K1",
            "content": "The record identifies Ravi Kumar as the recorded owner.",
            "source": "Synthetic test knowledge",
            "jurisdiction": "Andhra Pradesh",
            "category": "Ownership",
        }]

        unsafe_answers = [
            "I can guarantee legal ownership.",
            "This document is fraudulent.",
            "The property has clear title.",
        ]

        for unsafe_answer in unsafe_answers:
            response = json.dumps({
                "answer": unsafe_answer,
                "citations": [{
                    "chunk_id": "K1",
                    "quote": "The record identifies Ravi Kumar as the recorded owner.",
                }],
                "limitations": [],
            })

            with self.subTest(answer=unsafe_answer):
                with patch(
                    "app.ai.general_assistant.generate_text",
                    return_value=response,
                ):
                    result = answer_general_query(
                        "Who is the recorded owner of this property?",
                        chunks,
                    )

                self.assertEqual(len(result["citations"]), 1)
                self.assertIn(
                    "blocked an unsupported conclusion",
                    " ".join(result["limitations"]),
                )
                self.assertNotEqual(result["answer"], unsafe_answer)
                self.assertTrue(result["is_property_related"])

    def test_15_general_assistant_returns_insufficient_without_citations(self):
        chunks = [{
            "chunk_id": "K1",
            "content": "The record identifies Ravi Kumar.",
            "source": "Synthetic test knowledge",
        }]

        response = json.dumps({
            "answer": "The property is legally clear.",
            "citations": [],
            "limitations": [],
        })

        with patch(
            "app.ai.general_assistant.generate_text",
            return_value=response,
        ):
            result = answer_general_query(
                "Is this property legally clear?",
                chunks,
            )

        self.assertEqual(result["citations"], [])
        self.assertIn("insufficient", result["answer"].lower())
        self.assertTrue(result["is_property_related"])

    def test_16_general_assistant_allows_negated_fraud_statement(self):
        chunks = [{
            "chunk_id": "K1",
            "content": "The report does not establish that the document is fraudulent.",
            "source": "Synthetic test knowledge",
        }]

        response = json.dumps({
            "answer": "The document is not fraudulent based on the supplied evidence.",
            "citations": [{
                "chunk_id": "K1",
                "quote": "The report does not establish that the document is fraudulent.",
            }],
            "limitations": [],
        })

        with patch(
            "app.ai.general_assistant.generate_text",
            return_value=response,
        ):
            result = answer_general_query(
                "Is this property document fraudulent?",
                chunks,
            )

        self.assertIn("not fraudulent", result["answer"].lower())
        self.assertEqual(len(result["citations"]), 1)

    def test_14_document_pipeline_digital_pdf(self):
        pdf_bytes = create_digital_pdf()

        with patch(
            "app.documents.document_pipeline.extract_property_facts",
            return_value={"document_type": "PROPERTY SALE DEED"},
        ):
            result = process_document(
                pdf_bytes,
                "application/pdf",
            )

        self.assertEqual(result["page_count"], 1)
        self.assertFalse(result["ocr_used"])
        self.assertTrue(result["chunks"])
        self.assertIn("Ravi Kumar", result["full_text"])


if __name__ == "__main__":
    unittest.main()
