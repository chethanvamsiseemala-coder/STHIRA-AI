"""Document processing only. An extracted fact is not an official finding."""
import logging
import math
from uuid import uuid4

import httpx
from fastapi import HTTPException
from starlette.concurrency import run_in_threadpool
from app.core.config import settings
from app.database.supabase_client import SupabaseClient
from app.services.document_reader import lookup, get_document_bytes

log = logging.getLogger(__name__)
MODEL = "gemini-embedding-001"
BATCH = 16


def extract(data, mime):
    from app.documents.document_pipeline import process_document
    return process_document(data, mime)


def embed(texts):
    from app.ai.gemini_client import generate_embeddings, _select_embedding_model
    if _select_embedding_model().removeprefix("models/") != MODEL:
        raise ValueError("Incompatible embedding model")
    return generate_embeddings(texts)


def prepare(result):
    if result.get("error"):
        raise ValueError("Extraction failed")
    pages = {p["page_number"]:p["text"] for p in result["pages"]}
    chunks = result.get("chunks") or []
    if not chunks or [c["chunk_index"] for c in chunks] != list(range(len(chunks))):
        raise ValueError("Missing or inconsistent chunks")
    for chunk in chunks:
        if not chunk["content"].strip() or chunk["content"] not in pages[chunk["page_number"]]:
            raise ValueError("Invalid chunk")
    warnings = []
    if result.get("warnings"):
        warnings.append("Check extraction quality against original pages.")
    facts = result.get("facts") or {}
    if facts.get("error"):
        raise ValueError("Fact extraction failed")
    evidence = facts.get("evidence") or []
    rows = []
    for field, value in facts.items():
        if field in {"error","evidence","warnings","warning","confidence","metadata"}:
            continue
        if value in (None, "", [], {}) or (isinstance(value,dict) and not any(value.values())):
            continue
        row = {"field":field, "value":value}
        for e in evidence:
            if not isinstance(e,dict) or e.get("field") != field:
                continue
            page, quote = e.get("page_number"), e.get("quote")
            if (type(page) is int and isinstance(quote,str) and quote.strip()
                    and quote in pages.get(page,"")):
                row.update(page=page, quote=quote)
                break
        rows.append(row)
    if not rows:
        warnings.append("Text indexed without extracted facts. Review manually.")
    elif any("quote" not in row for row in rows):
        warnings.append("Some extracted fields have no verified source quote.")
    if facts.get("extent") is not None and not facts.get("extent_unit"):
        warnings.append("Extent unit missing. Do not compare or value this area.")
    return dict(facts=rows, chunks=[dict(c) for c in chunks],
                document_type=result.get("document_type"), ocr_used=bool(result.get("ocr_used")),
                warnings=warnings)


def attach(batch, vectors):
    if len(vectors) != len(batch):
        raise ValueError("Embedding count mismatch")
    for c, v in zip(batch,vectors):
        if (len(v)!=768 or not any(v) or
            not all(type(x) in (int,float) and math.isfinite(x) for x in v)):
            raise ValueError("Invalid embedding")
        c["embedding"]=v


async def rpc(job, action, payload=None):
    if not settings.SUPABASE_SECRET_KEY or not settings.SUPABASE_URL.startswith("https://"):
        raise HTTPException(503,"Storage configuration unavailable")
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r=await client.post(settings.SUPABASE_URL+"/rest/v1/rpc/sthira_document_job",
                headers={"apikey":settings.SUPABASE_SECRET_KEY},
                json={**job,"p_action":action,"p_data":payload or {}})
            if not r.is_success:
                log.error("Processing RPC %s returned HTTP %s",action,r.status_code)
                raise HTTPException(502,"Processing RPC failed. Check migration 007 and server permissions.")
            return r.json()["state"]
    except (httpx.RequestError,KeyError,TypeError,ValueError):
        raise HTTPException(503,"Processing database unavailable") from None


async def run(job, document_id, user, token, investigation_id):
    stage = "reading"
    try:
        data, meta = await get_document_bytes(document_id,user,token,investigation_id=investigation_id)
        stage = "extracting"
        if await rpc(job,"progress",{"stage":stage}) != "ok":
            return
        result = await run_in_threadpool(extract,data,meta["file_type"])
        payload = prepare(result)
        stage = "embedding"
        chunks = payload["chunks"]
        for i in range(0,len(chunks),BATCH):
            if await rpc(job,"progress",{"stage":stage}) != "ok":
                return
            batch = chunks[i:i+BATCH]
            vectors = await run_in_threadpool(embed,[c["content"] for c in batch])
            attach(batch,vectors)
        stage = "saving"
        if await rpc(job,"progress",{"stage":stage}) == "ok":
            await rpc(job,"finish",payload)
    except Exception as error:
        log.error("Document %s failed in %s (%s)",document_id,stage,type(error).__name__)
        try:
            await rpc(job,"fail",{"reason":stage})
        except Exception:
            log.error("Could not update job %s. Check status before retry.",document_id)


async def start(document_id,user,token,background):
    row = await lookup(document_id,user,token)
    job = dict(p_owner=str(user.id),p_document=str(document_id),p_run=str(uuid4()))
    state = await rpc(job,"claim")
    if state=="missing":
        raise HTTPException(404,"Document not found")
    if state=="closed":
        raise HTTPException(409,"Investigation closed")
    if state=="claimed":
        background.add_task(run,job,document_id,user,token,row["investigation_id"])
    elif state not in ("processing","completed"):
        raise HTTPException(502,"Unknown job status")
    return {"document_id":document_id,"processing_status":"completed" if state=="completed" else "processing",
            "started":state=="claimed"}


async def status(document_id,user,token):
    db=SupabaseClient(token)
    params={"user_id":f"eq.{user.id}", "id":f"eq.{document_id}", "limit":"1",
            "select":"processing_status,updated_at,metadata"}
    rows=await db.select(table="documents",params=params)
    if not rows:
        raise HTTPException(404,"Document not found")
    row=rows[0]
    info=(row.get("metadata") or {}).get("processing") or {}
    return {"document_id":document_id,"processing_status":row["processing_status"],
            "updated_at":row["updated_at"], **{k:info.get(k) for k in
            ("stage","facts","chunks","warnings","ocr_used","reason")}}
