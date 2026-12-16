
import unittest

import pymupdf

from app.ai.gemini_client import (
    generate_text,
    generate_embedding,
    generate_embeddings,
)

from app.documents.pdf_processor import extract_pdf_text
from app.documents.property_extractor import extract_property_facts
from app.rag.chunker import chunk_pages


class TestPriyaRound2(unittest.TestCase):

    def create_pdf(self, page_texts):
        document = pymupdf.open()

        for text in page_texts:
            page = document.new_page()
            page.insert_text((72, 72), text)

        pdf_bytes = document.tobytes()
        document.close()

        return pdf_bytes

    def test_real_gemini_generation(self):
        response = generate_text(
            "Reply with exactly: STHIRA TEST PASSED"
        )

        self.assertIn("STHIRA TEST PASSED", response)

    def test_real_gemini_embedding(self):
        vector = generate_embedding(
            "Synthetic property document embedding test"
        )

        self.assertEqual(len(vector), 768)
        self.assertTrue(all(isinstance(x, float) for x in vector))

    def test_real_gemini_batch_embeddings(self):
        vectors = generate_embeddings([
            "Synthetic property ownership test",
            "Synthetic property mortgage test"
        ])

        self.assertEqual(len(vectors), 2)

        for vector in vectors:
            self.assertEqual(len(vector), 768)
            self.assertTrue(all(isinstance(x, float) for x in vector))

    def test_pdf_extraction(self):
        pdf_bytes = self.create_pdf([
            "Synthetic property document with sufficient text for extraction."
        ])

        result = extract_pdf_text(pdf_bytes)

        self.assertEqual(result["page_count"], 1)
        self.assertEqual(result["pages"][0]["page_number"], 1)
        self.assertIn("Synthetic property document", result["full_text"])

    def test_multipage_pdf(self):
        pdf_bytes = self.create_pdf([
            "Synthetic property document page one with enough text.",
            "Synthetic property document page two with enough text."
        ])

        result = extract_pdf_text(pdf_bytes)

        self.assertEqual(result["page_count"], 2)
        self.assertEqual(
            [p["page_number"] for p in result["pages"]],
            [1, 2]
        )

    def test_invalid_pdf(self):
        result = extract_pdf_text(b"This is not a PDF")

        self.assertIn("error", result)
        self.assertEqual(result["page_count"], 0)

    def test_empty_pdf_input(self):
        result = extract_pdf_text(b"")

        self.assertIn("error", result)

    def test_missing_property_fields(self):
        pages = [{
            "page_number": 1,
            "text": "A document with no identifiable property details."
        }]

        result = extract_property_facts(pages)

        self.assertIsNone(result["owner_name"])
        self.assertIsNone(result["survey_number"])
        self.assertIsNone(result["registration_number"])

    def test_structured_property_extraction(self):
        pages = [{
            "page_number": 1,
            "text": (
                "SALE DEED. Seller: Ravi Kumar. "
                "Buyer: Priya Sharma. Survey Number: 125/2. "
                "Village: Gannavaram. District: Krishna. "
                "Extent: 1200 square yards. "
                "Registration Number: 4567/2025."
            )
        }]

        result = extract_property_facts(pages)

        self.assertEqual(result["document_type"], "SALE DEED")
        self.assertEqual(result["seller_name"], "Ravi Kumar")
        self.assertEqual(result["buyer_name"], "Priya Sharma")
        self.assertEqual(result["survey_number"], "125/2")

        for evidence in result["evidence"]:
            page_text = pages[0]["text"]
            self.assertIn(evidence["quote"], page_text)

    def test_chunk_generation(self):
        pages = [
            {
                "page_number": 1,
                "text": "Property ownership details. " * 100
            },
            {
                "page_number": 2,
                "text": "Mortgage and release details. " * 100
            }
        ]

        chunks = chunk_pages(pages)

        self.assertGreater(len(chunks), 0)

        for index, chunk in enumerate(chunks):
            self.assertEqual(chunk["chunk_index"], index)
            self.assertTrue(chunk["content"])
            self.assertLessEqual(len(chunk["content"]), 800)

        self.assertEqual(
            {chunk["page_number"] for chunk in chunks},
            {1, 2}
        )

    def test_empty_pages_do_not_create_chunks(self):
        chunks = chunk_pages([
            {"page_number": 1, "text": ""},
            {"page_number": 2, "text": "   "}
        ])

        self.assertEqual(chunks, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
