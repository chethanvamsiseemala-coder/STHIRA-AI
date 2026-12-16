
from pathlib import Path
import pymupdf as fitz


OUTPUT_DIR = Path(__file__).parent / "synthetic_samples"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DOCUMENTS = {
    "matching_property_deed.pdf": [
        "SYNTHETIC TEST DOCUMENT - NOT A REAL PROPERTY RECORD",
        "DOCUMENT TYPE: SALE DEED",
        "Owner Name: Ravi Kumar",
        "Buyer Name: Priya Sharma",
        "Survey Number: 125/2",
        "Village: Gannavaram",
        "District: Krishna",
        "Extent: 1200 square yards",
        "Registration Number: SYNTHETIC-001",
    ],
    "matching_property_record.pdf": [
        "SYNTHETIC TEST DOCUMENT - NOT A REAL PROPERTY RECORD",
        "DOCUMENT TYPE: PROPERTY RECORD",
        "Owner Name: Ravi Kumar",
        "Survey Number: 125/2",
        "Village: Gannavaram",
        "District: Krishna",
        "Extent: 1200 square yards",
        "Record Reference: SYNTHETIC-002",
    ],
    "mismatching_property_deed.pdf": [
        "SYNTHETIC TEST DOCUMENT - NOT A REAL PROPERTY RECORD",
        "DOCUMENT TYPE: SALE DEED",
        "Owner Name: Ravi Kumar",
        "Buyer Name: Priya Sharma",
        "Survey Number: 125/2",
        "Village: Gannavaram",
        "District: Krishna",
        "Extent: 1200 square yards",
        "Registration Number: SYNTHETIC-003",
    ],
    "mismatching_property_record.pdf": [
        "SYNTHETIC TEST DOCUMENT - NOT A REAL PROPERTY RECORD",
        "DOCUMENT TYPE: PROPERTY RECORD",
        "Owner Name: Ravi Kumar",
        "Survey Number: 999/8",
        "Village: Vijayawada",
        "District: Krishna",
        "Extent: 900 square yards",
        "Record Reference: SYNTHETIC-004",
    ],
}


def create_pdf(filename: str, lines: list[str]) -> None:
    document = fitz.open()
    page = document.new_page()

    y = 60

    for line in lines:
        page.insert_text(
            (50, y),
            line,
            fontsize=12,
        )
        y += 35

    output_path = OUTPUT_DIR / filename
    document.save(output_path)
    document.close()

    print(f"Created: {output_path}")


if __name__ == "__main__":
    for filename, lines in DOCUMENTS.items():
        create_pdf(filename, lines)

    print("\nAll four synthetic test documents created.")
