"""Authenticated general property knowledge query endpoint."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

from app.api.processing import identity
from app.database.supabase_client import SupabaseClient


router = APIRouter(tags=["General property queries"])

DEFAULT_JURISDICTION = "Andhra Pradesh"
MAX_KNOWLEDGE_CHUNKS = 5

TELUGU_PROPERTY_TERMS = (
    "భూమి",
    "ఆస్తి",
    "పట్టా",
    "సర్వే",
    "రిజిస్ట్రేషన్",
    "విక్రయం",
    "దస్తావేజు",
    "యాజమాన్యం",
    "ఎన్‌కంబ్రెన్స్",
    "ఈసీ",
)


class GeneralQueryRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    question: str = Field(min_length=1, max_length=1000)


def _is_telugu_property_question(question: str) -> bool:
    return any(term in question for term in TELUGU_PROPERTY_TERMS)


def _prepare_question(question: str) -> str:
    if _is_telugu_property_question(question):
        return (
            "Property-related question. "
            "The original question is in Telugu; "
            "understand and answer it in the same language. "
            f"Original question: {question}"
        )

    return question


def _generate_query_embedding(question: str) -> list[float]:
    from app.ai.gemini_client import (
        _select_embedding_model,
        generate_embedding,
    )
    from app.services.document_processing import attach

    model = _select_embedding_model().removeprefix("models/")

    if model != "gemini-embedding-001":
        raise ValueError("Incompatible embedding model.")

    vector = generate_embedding(question)

    # Reuse the existing vector validation.
    attach([{}], [vector])

    return vector


def _validated_knowledge_chunks(rows) -> list:
    if not isinstance(rows, list):
        raise ValueError("Invalid knowledge retrieval response.")

    chunks = []

    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid knowledge retrieval record.")

        chunk_id = row.get("chunk_id")
        content = row.get("content")
        source_name = row.get("source_name")
        source_url = row.get("source_url")
        jurisdiction = row.get("jurisdiction")
        category = row.get("category")

        try:
            UUID(str(chunk_id))
        except (ValueError, TypeError, AttributeError):
            raise ValueError("Invalid knowledge chunk identifier.") from None

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Invalid knowledge chunk content.")

        if not isinstance(source_name, str) or not source_name.strip():
            raise ValueError("Invalid knowledge source.")

        if not isinstance(source_url, str) or not source_url.strip():
            raise ValueError("Invalid knowledge source URL.")

        if not isinstance(jurisdiction, str) or not jurisdiction.strip():
            raise ValueError("Invalid knowledge jurisdiction.")

        if not isinstance(category, str) or not category.strip():
            raise ValueError("Invalid knowledge category.")

        chunks.append({
            "chunk_id": str(chunk_id),
            "content": content,
            "source": source_name,
            "jurisdiction": jurisdiction,
            "category": category,
        })

    return chunks[:MAX_KNOWLEDGE_CHUNKS]


def _insufficient_evidence(reason: str) -> dict:
    return {
        "answer": (
            "There is insufficient verified knowledge evidence "
            "to provide a reliable property explanation. "
            "Please verify the matter with the appropriate "
            "registration or revenue authority."
        ),
        "citations": [],
        "insufficient_evidence": True,
        "limitations": [reason],
        "is_property_related": True,
    }


@router.post("/general-query")
async def general_query(
    body: GeneralQueryRequest,
    session=Depends(identity),
):
    _, access_token = session

    try:
        embedding = await run_in_threadpool(
            _generate_query_embedding,
            body.question,
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Knowledge retrieval is temporarily unavailable.",
        ) from None

    try:
        rows = await SupabaseClient(access_token).rpc(
            function_name="match_knowledge_chunks",
            payload={
                "query_embedding": embedding,
                "match_count": MAX_KNOWLEDGE_CHUNKS,
                "filter_jurisdiction": DEFAULT_JURISDICTION,
                "filter_category": None,
            },
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Knowledge retrieval is temporarily unavailable.",
        ) from None

    try:
        knowledge_chunks = _validated_knowledge_chunks(rows)
    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="Invalid knowledge retrieval response.",
        ) from None

    try:
        from app.ai.general_assistant import answer_general_query

        assistant_question = _prepare_question(body.question)

        result = await run_in_threadpool(
            answer_general_query,
            assistant_question,
            knowledge_chunks,
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Answer generation is temporarily unavailable.",
        ) from None

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=502,
            detail="Invalid answer generation response.",
        )

    limitations = result.get("limitations", [])

    if not isinstance(limitations, list):
        limitations = []

    # The assistant currently reports internal generation failures
    # in limitations. Never return those exception details to clients.
    if any(
        isinstance(item, str)
        and item.startswith("General assistant failed:")
        for item in limitations
    ):
        raise HTTPException(
            status_code=503,
            detail="Answer generation is temporarily unavailable.",
        )

    citations = result.get("citations", [])

    if not isinstance(citations, list):
        citations = []

    answer = result.get("answer")

    if not isinstance(answer, str) or not answer.strip():
        return _insufficient_evidence(
            "The assistant did not produce a reliable answer."
        )

    insufficient = (
        not knowledge_chunks
        or not citations
        or result.get("is_property_related") is not True
    )

    if insufficient:
        return _insufficient_evidence(
            "The available verified knowledge does not support "
            "a sufficiently grounded answer."
        )

    return {
        "answer": answer,
        "citations": citations,
        "insufficient_evidence": False,
        "limitations": limitations,
        "is_property_related": True,
    }
