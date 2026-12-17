
"""PDF investigation report generator for STHIRA AI."""

from io import BytesIO
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)


def _register_fonts():
    """Register Unicode fonts when available; otherwise use built-in fonts."""

    candidates = [
        (
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ),
        (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ),
    ]

    for regular, bold in candidates:
        try:
            pdfmetrics.registerFont(TTFont("STHIRA", regular))
            pdfmetrics.registerFont(TTFont("STHIRA-Bold", bold))
            return "STHIRA", "STHIRA-Bold"
        except Exception:
            continue

    return "Helvetica", "Helvetica-Bold"


def _safe(value):
    """Safely convert values into report text."""

    if value is None or value == "":
        return "Not provided"

    if isinstance(value, (dict, list, tuple)):
        value = str(value)

    return escape(str(value))


def _footer(canvas, document):
    """Add footer and page number."""

    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D1D5DB"))
    canvas.line(18 * mm, 15 * mm, 192 * mm, 15 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#6B7280"))
    canvas.drawString(18 * mm, 10 * mm, "STHIRA AI | Know Before You Own")
    canvas.drawRightString(
        192 * mm, 10 * mm, f"Page {document.page}"
    )
    canvas.restoreState()


def generate_investigation_report(report_data):
    """Generate an investigation PDF and return its bytes."""

    if not isinstance(report_data, dict):
        raise TypeError("report_data must be a dictionary.")

    regular_font, bold_font = _register_fonts()
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
        title="STHIRA AI Property Investigation Report",
        author="STHIRA AI",
    )

    base = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "SthiraTitle",
        parent=base["Title"],
        fontName=bold_font,
        fontSize=21,
        leading=27,
        textColor=colors.HexColor("#163A5F"),
        alignment=TA_CENTER,
        spaceAfter=8,
    )

    subtitle_style = ParagraphStyle(
        "SthiraSubtitle",
        parent=base["Normal"],
        fontName=regular_font,
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=18,
    )

    heading_style = ParagraphStyle(
        "SthiraHeading",
        parent=base["Heading2"],
        fontName=bold_font,
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#163A5F"),
        spaceBefore=12,
        spaceAfter=7,
    )

    body_style = ParagraphStyle(
        "SthiraBody",
        parent=base["BodyText"],
        fontName=regular_font,
        fontSize=9,
        leading=14,
        spaceAfter=6,
    )

    small_style = ParagraphStyle(
        "SthiraSmall",
        parent=body_style,
        fontSize=8,
        leading=11,
    )

    story = []

    story.append(Paragraph("STHIRA AI", title_style))
    story.append(
        Paragraph("PROPERTY INVESTIGATION REPORT", subtitle_style)
    )

    report_id = _safe(report_data.get("report_id"))
    generated = datetime.now(timezone.utc).strftime(
        "%d %B %Y, %H:%M UTC"
    )

    metadata = [
        ["Report ID", report_id],
        ["Generated", generated],
        ["Verification status", "Investigation findings only"],
    ]

    metadata_table = Table(metadata, colWidths=[48 * mm, 125 * mm])
    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF1F8")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1F2937")),
        ("FONTNAME", (0, 0), (0, -1), bold_font),
        ("FONTNAME", (1, 0), (1, -1), regular_font),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(metadata_table)
    story.append(Spacer(1, 10))

    property_data = report_data.get("property") or {}
    story.append(Paragraph("1. Property Details", heading_style))

    if isinstance(property_data, dict):
        property_rows = [
            [_safe(key.replace("_", " ").title()), _safe(value)]
            for key, value in property_data.items()
        ]
    else:
        property_rows = [["Property", _safe(property_data)]]

    if not property_rows:
        property_rows = [["Property details", "Not provided"]]

    property_table = Table(
        property_rows,
        colWidths=[55 * mm, 118 * mm],
    )

    property_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), bold_font),
        ("FONTNAME", (1, 0), (1, -1), regular_font),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    story.append(property_table)

    story.append(Paragraph("2. Executive Summary", heading_style))
    story.append(Paragraph(
        _safe(report_data.get("executive_summary")),
        body_style,
    ))

    story.append(Paragraph("3. Investigation Findings", heading_style))
    findings = report_data.get("findings") or []

    if not findings:
        story.append(Paragraph("No findings supplied.", body_style))
    else:
        for index, finding in enumerate(findings, start=1):
            if isinstance(finding, dict):
                heading = _safe(finding.get("title", f"Finding {index}"))
                status = _safe(finding.get("status", "Not assessed"))
                detail = _safe(finding.get("description", ""))

                story.append(KeepTogether([
                    Paragraph(f"{index}. {heading} - {status}", body_style),
                    Paragraph(detail, small_style),
                ]))
            else:
                story.append(Paragraph(
                    f"{index}. {_safe(finding)}", body_style
                ))

    story.append(Paragraph("4. Due-Diligence Checklist", heading_style))
    checklist = report_data.get("checklist") or []

    if checklist:
        rows = [["Check", "Status", "Notes"]]

        for item in checklist:
            if isinstance(item, dict):
                rows.append([
                    Paragraph(
                        _safe(item.get("title", item.get("item_id"))),
                        small_style,
                    ),
                    Paragraph(
                        _safe(item.get("status", "not_searched")),
                        small_style,
                    ),
                    Paragraph(_safe(item.get("notes")), small_style),
                ])

        if len(rows) > 1:
            table = Table(
                rows,
                colWidths=[60 * mm, 42 * mm, 71 * mm],
                repeatRows=1,
            )

            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#163A5F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), bold_font),
                ("FONTNAME", (0, 1), (-1, -1), regular_font),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]))

            story.append(table)
        else:
            story.append(Paragraph("No checklist items supplied.", body_style))
    else:
        story.append(Paragraph("No checklist supplied.", body_style))

    story.append(Paragraph("5. Valuation Information", heading_style))
    valuation = report_data.get("valuation") or {}

    if isinstance(valuation, dict) and valuation:
        valuation_rows = [
            [_safe(key.replace("_", " ").title()), _safe(value)]
            for key, value in valuation.items()
        ]

        valuation_table = Table(
            valuation_rows,
            colWidths=[65 * mm, 108 * mm],
        )

        valuation_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), bold_font),
            ("FONTNAME", (1, 0), (1, -1), regular_font),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))

        story.append(valuation_table)
    else:
        story.append(Paragraph("Valuation data not supplied.", body_style))

    story.append(Paragraph("6. Evidence References", heading_style))
    evidence = report_data.get("evidence") or []

    if evidence:
        for index, item in enumerate(evidence, start=1):
            story.append(Paragraph(
                f"{index}. {_safe(item)}", small_style
            ))
    else:
        story.append(Paragraph("No evidence references supplied.", body_style))

    story.append(Paragraph("7. Recommendations", heading_style))
    recommendations = report_data.get("recommendations") or []

    if recommendations:
        for item in recommendations:
            story.append(Paragraph(
                f"- {_safe(item)}", body_style
            ))
    else:
        story.append(Paragraph(
            "No recommendations supplied.", body_style
        ))

    story.append(Spacer(1, 12))
    story.append(Paragraph("Important Disclaimer", heading_style))
    story.append(Paragraph(
        "This report is an informational due-diligence aid. It is not a "
        "legal opinion, certified valuation, title guarantee, or official "
        "government verification. A status of not_searched or missing "
        "information does not mean that a property is safe or free from "
        "encumbrances. Confirm original documents and current records with "
        "the relevant authorities and qualified professionals before "
        "making a transaction.",
        small_style,
    ))

    document.build(
        story,
        onFirstPage=_footer,
        onLaterPages=_footer,
    )

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
