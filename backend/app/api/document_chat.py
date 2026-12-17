"""Authenticated, single-turn investigation questions."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool
from app.api.processing import identity
from app.database.supabase_client import SupabaseClient
from app.services.investigation_service import get_investigation
from app.services.document_processing import attach

router = APIRouter(tags=["Document questions"])


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=1000)


def embed_query(question):
    from app.ai.gemini_client import generate_embedding, _select_embedding_model
    if _select_embedding_model().removeprefix("models/") != "gemini-embedding-001":
        raise ValueError("Incompatible embedding model")
    v = generate_embedding(question)
    attach([{}], [v])
    return v


def insufficient(reason):
    return dict(answer="The indexed documents do not provide enough verified evidence.",
                citations=[], insufficient_evidence=True, limitations=[reason])


@router.post("/investigations/{investigation_id}/ask")
async def ask(investigation_id: UUID, body: Question, session=Depends(identity)):
    user, token = session
    await get_investigation(investigation_id=investigation_id, current_user=user,
                            access_token=token)
    try:
        vector = await run_in_threadpool(embed_query, body.question)
    except Exception:
        raise HTTPException(503, "Question embedding unavailable.") from None
    rows = await SupabaseClient(token).rpc(function_name="match_document_chunks", payload={
        "query_embedding": vector, "filter_investigation_id": str(investigation_id),
        "match_count": 5})
    if not isinstance(rows, list) or any(not isinstance(r, dict) or
            r.get("investigation_id") != str(investigation_id) for r in rows):
        raise HTTPException(502, "Invalid retrieval response.")
    if not rows:
        return insufficient("No indexed text found for this investigation.")
    try:
        from app.rag.answer_generator import generate_grounded_answer
        result = await run_in_threadpool(generate_grounded_answer, body.question, rows)
    except Exception:
        raise HTTPException(503, "Answer generation unavailable.") from None
    if any(str(x).startswith("Answer generation failed:") for x in result.get("limitations", [])):
        raise HTTPException(503, "Answer generation unavailable.")
    if result.get("insufficient_evidence") is not False or not result.get("citations"):
        return insufficient("Review the original documents or add relevant evidence.")
    return result
