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
        "valuation": {},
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
