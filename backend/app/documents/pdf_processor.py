import pymupdf as fitz


MAX_FILE_SIZE = 25 * 1024 * 1024
MAX_PAGES = 500
MIN_TEXT_LENGTH = 30


def extract_pdf_text(file_bytes: bytes) -> dict:
    """
    Extract text from a PDF without saving it to disk.

    Returns page-wise text, full text, and an OCR requirement flag.
    Page numbers start at 1.
    """

    result = {
        "page_count": 0,
        "pages": [],
        "full_text": "",
        "ocr_required": False
    }

    if not isinstance(file_bytes, bytes) or not file_bytes:
        result["error"] = "Empty or invalid PDF input."
        return result

    if len(file_bytes) > MAX_FILE_SIZE:
        result["error"] = "PDF exceeds the 25 MB size limit."
        return result

    document = None

    try:
        document = fitz.open(stream=file_bytes, filetype="pdf")

        if document.needs_pass:
            result["error"] = "Password-protected PDF is not supported."
            return result

        if document.page_count == 0:
            result["error"] = "PDF contains no pages."
            return result

        if document.page_count > MAX_PAGES:
            result["error"] = "PDF exceeds the 500-page limit."
            return result

        pages = []
        all_text = []
        ocr_required = False

        for index, page in enumerate(document):
            text = page.get_text("text").strip()

            page_needs_ocr = len(text) < MIN_TEXT_LENGTH

            if page_needs_ocr:
                ocr_required = True

            pages.append({
                "page_number": index + 1,
                "text": text,
                "ocr_required": page_needs_ocr
            })

            if text:
                all_text.append(text)

        result["page_count"] = document.page_count
        result["pages"] = pages
        result["full_text"] = "\n\n".join(all_text)
        result["ocr_required"] = ocr_required

        return result

    except Exception as exc:
        result["error"] = f"PDF extraction failed: {str(exc)}"
        return result

    finally:
        if document is not None:
            document.close()
