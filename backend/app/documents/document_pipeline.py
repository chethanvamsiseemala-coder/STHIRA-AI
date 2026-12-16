
from app.documents.pdf_processor import (
    extract_pdf_text,
    MAX_FILE_SIZE,
)
from app.documents.ocr_processor import (
    extract_image_text,
    extract_scanned_pdf,
    SUPPORTED_IMAGE_TYPES,
)
from app.documents.property_extractor import extract_property_facts
from app.rag.chunker import chunk_pages


SUPPORTED_MIME_TYPES = {
    "application/pdf",
    *SUPPORTED_IMAGE_TYPES,
}


def _error_result(message: str) -> dict:
    return {
        "document_type": None,
        "page_count": 0,
        "pages": [],
        "full_text": "",
        "facts": {},
        "chunks": [],
        "ocr_used": False,
        "warnings": [message],
        "error": message,
    }


def process_document(
    file_bytes: bytes,
    mime_type: str
) -> dict:
    """
    Unified in-memory document processing pipeline.

    Supports PDF, JPEG, PNG and WEBP.

    Processing stages:
    1. Validate input.
    2. Extract digital PDF text or perform OCR.
    3. Extract property facts with evidence validation.
    4. Generate page-aware RAG chunks.

    Embeddings and database insertion are handled separately.
    """

    if not isinstance(file_bytes, bytes) or not file_bytes:
        return _error_result("Empty or invalid document input.")

    if len(file_bytes) > MAX_FILE_SIZE:
        return _error_result(
            "Document exceeds the 25 MB size limit."
        )

    if mime_type not in SUPPORTED_MIME_TYPES:
        return _error_result(
            "Unsupported document type. "
            "Use PDF, JPEG, PNG or WEBP."
        )

    warnings = []
    ocr_used = False

    # Stage 1: Extract document text.
    if mime_type == "application/pdf":

        extracted = extract_scanned_pdf(file_bytes)

        if extracted.get("error"):
            return _error_result(extracted["error"])

        pages = extracted.get("pages", [])
        page_count = extracted.get("page_count", 0)
        full_text = extracted.get("full_text", "")
        ocr_used = extracted.get("ocr_used", False)

        warnings.extend(extracted.get("warnings", []))

    else:
        # Images are treated as single-page documents.
        try:
            image_text = extract_image_text(
                file_bytes,
                mime_type,
            )

        except Exception as exc:
            return _error_result(
                f"Image text extraction failed: {exc}"
            )

        pages = [{
            "page_number": 1,
            "text": image_text,
            "ocr_required": True,
            "ocr_used": True,
            "ocr_uncertain": "[UNCLEAR]" in image_text,
        }]

        page_count = 1
        full_text = image_text
        ocr_used = True

        if "[UNCLEAR]" in image_text:
            warnings.append(
                "Unclear text detected in the image."
            )

    # Stage 2: Validate extracted page data.
    if not pages:
        return _error_result(
            "No document pages could be extracted."
        )

    # Stage 3: Extract property facts.
    facts = {}

    if full_text.strip():
        facts = extract_property_facts(pages)

        if facts.get("error"):
            warnings.append(facts["error"])

    else:
        warnings.append(
            "No readable text was available for property extraction."
        )

    # Stage 4: Create RAG chunks.
    chunks = chunk_pages(pages)

    if not chunks:
        warnings.append(
            "No readable text was available for chunking."
        )

    document_type = (
        facts.get("document_type")
        if isinstance(facts, dict)
        else None
    )

    return {
        "document_type": document_type,
        "page_count": page_count,
        "pages": pages,
        "full_text": full_text,
        "facts": facts,
        "chunks": chunks,
        "ocr_used": ocr_used,
        "warnings": warnings,
    }
