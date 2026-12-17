from fastapi import APIRouter, Depends, HTTPException, Response
from starlette.concurrency import run_in_threadpool

from app.api.review33 import (
    context, property_data, findings, NOTICE
)
from app.reports.report_generator import (
    generate_investigation_report
)
from app.verification.checklist_engine import (
    get_property_checklist
)

from app.verification.valuation_engine import estimate_property_value

router = APIRouter(
    prefix="/investigations",
    tags=["Investigation reports"],
)


@router.get("/{investigation_id}/report")
async def download_report(
    ctx=Depends(context),
    prop=Depends(property_data),
):
    db, uid, case, pid = ctx

    saved = await findings(ctx)
    rows = saved["findings"]

    if not rows:
        raise HTTPException(
            status_code=409,
            detail="Complete document verification first.",
        )

    evidence = []
    recommendations = []

    for row in rows:
        details = row.get("details") or {}

        for ref in details.get("evidence", []):
            evidence.append(
                f"Document: {ref.get('document_id')} | "
                f"Page: {ref.get('page_number')} | "
                f"Field: {ref.get('field')} | "
                f"Quote: {ref.get('quote')}"
            )

        action = row.get("recommended_action")
        if action and action not in recommendations:
            recommendations.append(action)

    valuation = {
        "status": "not_calculated",
        "reason": "Required extent or area unit not supplied.",
    }

    if prop.get("extent") is not None and prop.get("extent_unit"):
        try:
            valuation = estimate_property_value(
                extent=prop["extent"],
                extent_unit=prop["extent_unit"],
                asking_price=prop.get("asking_price"),
            )
        except (ValueError, TypeError) as exc:
            valuation = {
                "status": "not_calculated",
                "reason": str(exc),
            }

    report_data = {
        "report_id": case,
        "property": prop,
        "executive_summary": NOTICE,
        "findings": [
            {
                "title": row.get("title"),
                "status": row.get("status"),
                "description": row.get("explanation"),
            }
            for row in rows
        ],
        "checklist": get_property_checklist(
            prop["property_type"]
        )["checklist"],
        "valuation": valuation,
        "evidence": list(dict.fromkeys(evidence)),
        "recommendations": recommendations,
    }

    pdf = await run_in_threadpool(
        generate_investigation_report,
        report_data,
    )

    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                f'attachment; filename="STHIRA-{case}.pdf"',
            "Cache-Control": "private, no-store",
        },
    )
