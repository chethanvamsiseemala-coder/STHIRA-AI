
"""STHIRA AI Round 3C synthetic investigation demo generator."""

import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

from app.verification.verification_pipeline import run_verification


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "demo_artifacts" / "round3c"

BASE_PROPERTY = {
    "state": "Andhra Pradesh",
    "district": "Krishna",
    "mandal": "Penamaluru",
    "village": "Yanamalakuduru",
    "survey_number": "123/2",
    "subdivision": "A",
    "registration_number": "SYN-2025-001",
    "registration_year": 2025,
    "extent": 200,
    "extent_unit": "sq yards",
}


def make_document(doc_id, doc_type, **facts):
    defaults = {
        "state": "Andhra Pradesh",
        "district": "Krishna",
        "mandal": "Penamaluru",
        "village": "Yanamalakuduru",
        "survey_number": "123/2",
        "subdivision": "A",
        "registration_number": "SYN-2025-001",
        "registration_year": 2025,
        "extent": 200,
        "extent_unit": "sq yards",
        "owner_name": "Aarav Demo",
        "seller_name": "Aarav Demo",
        "buyer_name": "Nila Demo",
        "document_date": "2025-04-10",
        "page_number": 1,
        "quotation": "SYNTHETIC DEMO DATA — illustrative document content.",
        "evidence": "Synthetic sample; not an official record.",
    }
    defaults.update(facts)
    return {
        "document_id": doc_id,
        "document_type": doc_type,
        "facts": defaults,
    }


SCENARIOS = {
    "scenario_1_matching": {
        "title": "Matching property documents",
        "description": (
            "Two synthetic property documents contain matching "
            "property identifiers, owner details and extent."
        ),
        "registration_input": dict(BASE_PROPERTY),
        "investigation_type": "open_plot",
        "documents": [
            make_document("S1-DOC-001", "sale_deed"),
            make_document("S1-DOC-002", "property_record"),
        ],
        "expected": [
            "Property identifiers should match.",
            "No survey, village or extent conflict should be reported.",
            "No legal ownership guarantee is produced.",
            "Government checks remain user-assisted.",
        ],
        "actions": [
            "Review original registered sale deed.",
            "Obtain current official encumbrance certificate.",
            "Complete applicable government checks.",
            "Have title continuity reviewed by a qualified professional.",
        ],
        "questions": [
            "Do the two documents identify the same survey number?",
            "Which property details match across these documents?",
            "What official checks are still pending?",
        ],
    },
    "scenario_2_conflicting": {
        "title": "Conflicting survey, owner and extent",
        "description": (
            "Two synthetic documents contain different survey numbers, "
            "different owner names and different land extents."
        ),
        "registration_input": dict(BASE_PROPERTY),
        "investigation_type": "open_plot",
        "documents": [
            make_document(
                "S2-DOC-001",
                "sale_deed",
                owner_name="Aarav Demo",
                seller_name="Aarav Demo",
                survey_number="123/2",
                extent=200,
            ),
            make_document(
                "S2-DOC-002",
                "property_record",
                owner_name="Nila Demo",
                seller_name="Nila Demo",
                survey_number="123/3",
                extent=180,
            ),
        ],
        "expected": [
            "Survey number conflict should be reported.",
            "Extent conflict should be reported.",
            "Different owner_name should be reported as different_name "
            "because the documents have the same date.",
            "The second document should show a property identifier discrepancy.",
            "No automatic fraud conclusion should be made.",
        ],
        "actions": [
            "Compare the original registered documents.",
            "Verify the survey number and subdivision against official land records.",
            "Review the party names and supporting identity documents.",
            "Confirm the extent and boundaries using authoritative records.",
            "Seek qualified legal review before proceeding.",
        ],
        "questions": [
            "Which survey numbers conflict?",
            "Why is the owner name difference flagged?",
            "How different are the two stated extents?",
            "What should I verify before proceeding with registration?",
        ],
    },
    "scenario_3_mortgage": {
        "title": "Mortgage without supplied release evidence",
        "description": (
            "A synthetic sale deed and mortgage entry identify the same "
            "property. No corresponding release entry is supplied."
        ),
        "registration_input": dict(BASE_PROPERTY),
        "investigation_type": "open_plot",
        "documents": [
            make_document(
                "S3-DOC-001",
                "sale_deed",
                owner_name="Aarav Demo",
            ),
            make_document(
                "S3-DOC-002",
                "mortgage_record",
                mortgage_entries=[
                    {
                        "reference": "SYN-MORT-900",
                        "evidence": "Synthetic mortgage entry for demo only.",
                    }
                ],
            ),
        ],
        "expected": [
            "A mortgage observation should be generated.",
            "Status should include release_evidence_not_found.",
            "Absence of a release entry must not be described as proof "
            "that the mortgage is active.",
            "No real lender or government record has been checked.",
        ],
        "actions": [
            "Obtain an up-to-date official encumbrance certificate.",
            "Verify the mortgage reference with the relevant lender.",
            "Request and inspect any registered release or satisfaction document.",
            "Have a qualified professional review the liability before proceeding.",
        ],
        "questions": [
            "What mortgage reference appears in the supplied documents?",
            "Was a corresponding release entry supplied?",
            "Does missing release evidence prove the mortgage is active?",
            "What documents should I obtain next?",
        ],
    },
}


def watermark_page(pdf_canvas, doc):
    pdf_canvas.saveState()
    width, height = A4

    pdf_canvas.setFillColor(colors.Color(0.85, 0.1, 0.1, alpha=0.16))
    pdf_canvas.setFont("Helvetica-Bold", 24)
    pdf_canvas.translate(width / 2, height / 2)
    pdf_canvas.rotate(35)
    pdf_canvas.drawCentredString(
        0, 0, "SYNTHETIC DEMO DATA — NOT A LEGAL RECORD"
    )

    pdf_canvas.restoreState()
    pdf_canvas.saveState()
    pdf_canvas.setFont("Helvetica-Bold", 8)
    pdf_canvas.setFillColor(colors.red)
    pdf_canvas.drawString(
        15 * mm, 10 * mm, "SYNTHETIC DEMO DATA — NOT FOR LEGAL USE"
    )
    pdf_canvas.drawRightString(
        width - 15 * mm, 10 * mm, f"Page {doc.page}"
    )
    pdf_canvas.restoreState()


def generate_pdf(scenario_id, document, scenario, output_dir=OUTPUT):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = (
        f"{scenario_id}_{document['document_id']}.pdf"
    )
    path = output_dir / filename
    facts = document["facts"]

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="DemoTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.darkblue,
    ))
    styles.add(ParagraphStyle(
        name="Warning",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        textColor=colors.red,
        fontName="Helvetica-Bold",
    ))

    story = [
        Paragraph("SYNTHETIC PROPERTY INVESTIGATION DOCUMENT", styles["DemoTitle"]),
        Paragraph(
            "SYNTHETIC DEMO DATA — NOT A LEGAL RECORD",
            styles["Warning"],
        ),
        Spacer(1, 8 * mm),
        Paragraph(f"<b>Scenario:</b> {escape(scenario['title'])}", styles["Normal"]),
        Paragraph(f"<b>Document ID:</b> {escape(document['document_id'])}", styles["Normal"]),
        Paragraph(f"<b>Illustrative document type:</b> {escape(document['document_type'])}", styles["Normal"]),
        Spacer(1, 5 * mm),
        Paragraph("Illustrative property details", styles["Heading2"]),
    ]

    rows = [
        ["Field", "Synthetic value"],
        ["State", facts.get("state", "Not supplied")],
        ["District", facts.get("district", "Not supplied")],
        ["Mandal", facts.get("mandal", "Not supplied")],
        ["Village", facts.get("village", "Not supplied")],
        ["Survey number", facts.get("survey_number", "Not supplied")],
        ["Subdivision", facts.get("subdivision", "Not supplied")],
        ["Registration reference", facts.get("registration_number", "Not supplied")],
        ["Registration year", facts.get("registration_year", "Not supplied")],
        ["Owner name", facts.get("owner_name", "Not supplied")],
        ["Seller name", facts.get("seller_name", "Not supplied")],
        ["Buyer name", facts.get("buyer_name", "Not supplied")],
        ["Extent", f"{facts.get('extent', 'Not supplied')} {facts.get('extent_unit', '')}"],
        ["Document date", facts.get("document_date", "Not supplied")],
    ]

    table = Table(rows, colWidths=[55 * mm, 110 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.extend([table, Spacer(1, 6 * mm)])

    if facts.get("mortgage_entries"):
        story.append(Paragraph("Illustrative mortgage entries", styles["Heading2"]))
        for entry in facts["mortgage_entries"]:
            story.append(Paragraph(
                f"Reference: {escape(str(entry.get('reference')))}",
                styles["Normal"],
            ))
            story.append(Paragraph(
                escape(str(entry.get("evidence", ""))),
                styles["Normal"],
            ))

    story.extend([
        Spacer(1, 8 * mm),
        Paragraph("Important notice", styles["Heading2"]),
        Paragraph(
            "This document was generated solely for software demonstration "
            "and testing. All names, identifiers, dates, property details "
            "and references are synthetic. It is not issued by a government "
            "authority, bank, registrar, lender or property owner. It must "
            "not be used as proof of ownership, title, registration, "
            "encumbrance status or legal rights.",
            styles["Normal"],
        ),
    ])

    pdf = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
    )
    pdf.build(
        story,
        onFirstPage=watermark_page,
        onLaterPages=watermark_page,
    )
    return path


def run_all_demos(output_dir=None):
    output_dir = Path(output_dir) if output_dir is not None else OUTPUT
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {}

    for scenario_id, scenario in SCENARIOS.items():
        result = run_verification(
            scenario["registration_input"],
            scenario["documents"],
            scenario["investigation_type"],
        )

        pdf_files = []

        for doc in scenario["documents"]:
            pdf_path = generate_pdf(
                scenario_id,
                doc,
                scenario,
                output_dir=output_dir,
            )

            try:
                display_path = pdf_path.relative_to(ROOT)
            except ValueError:
                display_path = pdf_path

            pdf_files.append(str(display_path))

        manifest[scenario_id] = {
            "title": scenario["title"],
            "registration_input": scenario["registration_input"],
            "document_ids": [
                doc["document_id"] for doc in scenario["documents"]
            ],
            "pdf_files": pdf_files,
            "expected_findings": scenario["expected"],
            "expected_actions": scenario["actions"],
            "ai_chat_questions": scenario["questions"],
            "actual_pipeline_result": result,
            "synthetic_demo_only": True,
        }

    manifest_path = output_dir / "round3c_demo_results.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("Round 3C demo generation completed.")
    print(f"Output directory: {output_dir}")
    print(f"Scenarios: {len(manifest)}")
    print(f"PDF files: {sum(len(x['pdf_files']) for x in manifest.values())}")
    print(f"Results manifest: {manifest_path}")

    for scenario_id, data in manifest.items():
        print(f"\n{scenario_id}: {data['title']}")
        print("PDFs:")
        for filename in data["pdf_files"]:
            print(f"  {filename}")
        print(
            "Property matching statuses:",
            [x["status"] for x in data["actual_pipeline_result"]["property_matching"]],
        )
        print(
            "Finding fields:",
            [x["field"] for x in data["actual_pipeline_result"]["verification_findings"]],
        )

    return manifest


if __name__ == "__main__":
    run_all_demos()
