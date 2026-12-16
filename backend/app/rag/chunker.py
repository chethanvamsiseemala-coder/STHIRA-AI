
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


def chunk_pages(pages: list[dict]) -> list[dict]:
    chunks = []
    chunk_index = 0

    for page in pages:
        page_number = page.get("page_number")
        text = page.get("text", "")

        if not isinstance(page_number, int):
            continue

        if not isinstance(text, str):
            continue

        text = text.strip()

        if not text:
            continue

        start = 0

        while start < len(text):
            end = min(start + CHUNK_SIZE, len(text))

            # Prefer ending at a word boundary.
            if end < len(text):
                boundary = text.rfind(" ", start, end)

                if boundary > start:
                    end = boundary

            content = text[start:end].strip()

            if content:
                chunks.append({
                    "chunk_index": chunk_index,
                    "page_number": page_number,
                    "content": content
                })

                chunk_index += 1

            if end >= len(text):
                break

            next_start = max(0, end - CHUNK_OVERLAP)

            # Ensure forward progress.
            if next_start <= start:
                next_start = end

            start = next_start

    return chunks
