"""Review the authenticated caller's indexed documents. Never assert official clearance."""
from uuid import UUID
import httpx
from fastapi import APIRouter, Depends, HTTPException
from app.api.processing import identity
from app.services.investigation_service import get_investigation
from app.database.supabase_client import SupabaseClient
from app.core.config import settings
from app.verification.verification_pipeline import run_verification
from app.verification.checklist_engine import get_property_checklist
from app.connectors.government_service import PROPERTY_SOURCE_MAP, prepare_source_check

router = APIRouter(prefix="/investigations", tags=["Document verification"])
NOTICE = ("Document comparison only. No government records were retrieved. "
          "Missing evidence cannot establish ownership or mortgage clearance.")
MAP = {"conflict":"discrepancy", "different_name":"discrepancy",
       "different_reference":"discrepancy", "release_reference_matched":"potential_match"}
IDENT = {"district","mandal","village","state","survey_number","subdivision",
         "registration_number","registration_year"}


def review(prop, docs, facts, *, include_summary=False):
    by_id = {d["id"]:dict(document_id=d["id"], document_type=d.get("document_type") or d["id"],
                          facts={}) for d in docs}
    refs = []
    for row in facts:
        did, field = row["document_id"],row["field_name"]
        if did not in by_id or field == "evidence":
            continue
        data = by_id[did]["facts"]
        if field in data:
            raise HTTPException(409,"Duplicate field. Review extraction before comparing.")
        value = row["raw_value"]
        if field in ("mortgage_entries","release_entries","unresolved_liabilities"):
            if not isinstance(value,list) or (field!="unresolved_liabilities" and
                                              any(not isinstance(x,dict) for x in value)):
                raise HTTPException(409,"Review malformed financial entries.")
        if field=="boundaries" and not isinstance(value,dict):
            raise HTTPException(409,"Review malformed boundaries.")
        data[field] = value
        if row.get("page_number") and row.get("supporting_quote"):
            refs.append(dict(document_id=did, field=field, page_number=row["page_number"],
                             quote=row["supporting_quote"]))
    items = list(by_id.values())
    pipeline = run_verification(prop, items, prop["property_type"])
    results = []
    for m in pipeline["property_matching"]:
        results.append(dict(category="property_identity",field="identifiers",
            title="Property identifiers compared with submitted details",status=m["status"],
            severity="high" if m["conflicting_fields"] else "info", explanation=m["explanation"],
            recommended_action="Review conflicting and missing identifiers against original records.",
            document_ids=[m["document_id"]], comparison={
                k:v for k,v in m.items()
                if k not in ("document_id","document_type","source_references")
            }))
    results.extend(pipeline["verification_findings"])
    output = []
    for r in results:
        field, raw = r["field"],r["status"]
        keys = {field}
        if field in ("identifiers","property_identity"):
            keys = IDENT
        if field=="extent":
            keys.add("extent_unit")
        if field.startswith("boundary_"):
            keys.add("boundaries")
        if r["category"]=="encumbrance":
            keys |= {"mortgage_entries","release_entries","unresolved_liabilities"} | IDENT
        ids = list(dict.fromkeys(r["document_ids"]))
        evidence = [x for x in refs if x["document_id"] in ids and x["field"] in keys]
        status = raw if field=="identifiers" else MAP.get(raw,"insufficient_evidence")
        if status=="verified_match" and not {"district","village","survey_number"} <= {x["field"] for x in evidence}:
            status="potential_match"
        output.append({**{k:r[k] for k in ("category","field","severity","title","explanation","recommended_action")},
                       "status":status,"details":dict(engine_status=raw,document_ids=ids,
                            evidence=evidence,comparison=r.get("comparison"))})
    if include_summary:
        summary = {
            key: pipeline[key]
            for key in (
                "missing_evidence",
                "checklist",
                "valuation",
                "government_verification_requirements",
                "recommended_next_steps",
                "limitations",
                "live_government_retrieval_performed",
            )
        }
        return output, summary
    return output


async def save(uid, case, rows):
    if not settings.SUPABASE_SECRET_KEY or not settings.SUPABASE_URL.startswith("https://"):
        raise HTTPException(503,"Review storage unavailable")
    async with httpx.AsyncClient(timeout=45) as client:
        try:
            response = await client.post(settings.SUPABASE_URL.rstrip("/")+"/rest/v1/rpc/sthira_save_review",
                headers={"apikey":settings.SUPABASE_SECRET_KEY},
                json={"p_owner":uid,"p_case":case,"p_rows":rows})
            if response.is_success and response.json()==len(rows):
                return
        except (httpx.RequestError,ValueError):
            raise HTTPException(503,"Save unconfirmed. Check saved findings.") from None
    raise HTTPException(502,"Review save failed. Check migration 009 and database logs.")


async def context(investigation_id: UUID, session=Depends(identity)):
    user, token = session
    inv = await get_investigation(investigation_id=investigation_id,current_user=user,access_token=token)
    return SupabaseClient(token),str(user.id),str(investigation_id),inv.property_id


async def property_data(ctx=Depends(context)):
    db,uid,case,pid = ctx
    if not pid:
        raise HTTPException(409,"Investigation needs a linked property.")
    rows = await db.select(table="properties",params={"id":f"eq.{pid}","user_id":f"eq.{uid}",
        "select":"property_type,state,district,mandal,village,locality,survey_number,subdivision,"
                 "registration_number,registration_year,lpm_number,sro_name,"
                 "extent,extent_unit,asking_price"})
    if not rows:
        raise HTTPException(404,"Property unavailable")
    return rows[0]


@router.get("/{investigation_id}/checklist")
async def checklist(prop=Depends(property_data)):
    return get_property_checklist(prop["property_type"])


@router.get("/{investigation_id}/sources")
async def sources(prop=Depends(property_data)):
    kind = get_property_checklist(prop["property_type"])["property_type"]
    return {"live_retrieval_performed":False,
            "sources":[prepare_source_check(k,prop) for k in PROPERTY_SOURCE_MAP[kind]]}


@router.post("/{investigation_id}/verify")
async def verify(ctx=Depends(context),prop=Depends(property_data)):
    db,uid,case,_ = ctx
    filters={"user_id":f"eq.{uid}","investigation_id":f"eq.{case}"}
    docs = await db.select(table="documents",params={**filters,"select":"id,document_type,processing_status",
                                                   "order":"id.asc","limit":"11"})
    if not docs or any(d["processing_status"]!="completed" for d in docs):
        raise HTTPException(409,"Finish indexing all documents first.")
    if len(docs)>10:
        raise HTTPException(409,"Use up to ten documents per review.")
    facts = await db.select(table="extracted_facts",params={**filters,
        "select":"document_id,field_name,raw_value,page_number,supporting_quote","limit":"901"})
    if len(facts)>900:
        raise HTTPException(409,"Too many extracted fields for one review.")
    rows, summary = review(prop,docs,facts,include_summary=True)
    await save(uid,case,rows)
    return dict(investigation_id=case,documents_reviewed=len(docs),cross_document=len(docs)>1,
                findings=rows,notice=NOTICE,**summary)


@router.get("/{investigation_id}/findings")
async def findings(ctx=Depends(context)):
    db,uid,case,_=ctx
    rows = await db.select(table="findings",params={"user_id":f"eq.{uid}","investigation_id":f"eq.{case}",
        "agent_name":"eq.document_review_33","order":"created_at.desc,id.asc",
        "select":"id,category,field,title,status,severity,explanation,recommended_action,details,created_at"})
    return dict(investigation_id=case,findings=rows,notice=NOTICE)
