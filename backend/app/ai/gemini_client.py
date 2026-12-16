
import math
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError


# Load backend/.env regardless of the terminal's current directory.
BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Check backend/.env."
    )

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(timeout=30000),
)

EMBEDDING_DIMENSIONS = int(
    os.getenv("GEMINI_EMBEDDING_DIMENSIONS", "768")
)

if EMBEDDING_DIMENSIONS != 768:
    raise RuntimeError(
        "STHIRA AI requires exactly 768 embedding dimensions."
    )

MAX_RETRIES = 3
RETRY_DELAYS = (0.5, 1.0)

PREFERRED_GENERATION_MODELS = [
    "gemini-3.8-flash",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
]


def _is_temporary_error(exc: Exception) -> bool:
    """Return True only for Gemini API 429 and 503 errors."""
    if not isinstance(exc, APIError):
        return False

    status_code = getattr(exc, "code", None)

    if status_code is None:
        response = getattr(exc, "response", None)
        status_code = getattr(response, "status_code", None)

    try:
        return int(status_code) in (429, 503)
    except (TypeError, ValueError):
        return False


def _call_with_retries(operation):
    """Retry temporary Gemini API failures with bounded backoff."""
    for attempt in range(MAX_RETRIES):
        try:
            return operation()

        except Exception as exc:
            if not _is_temporary_error(exc):
                raise

            if attempt == MAX_RETRIES - 1:
                raise

            time.sleep(RETRY_DELAYS[attempt])


def _validate_embedding(values) -> list[float]:
    """Validate one embedding vector for Supabase pgvector."""
    if values is None:
        raise RuntimeError("Gemini returned an empty vector.")

    vector = []

    for value in values:
        if isinstance(value, bool):
            raise RuntimeError(
                "Embedding contains a non-numeric boolean value."
            )

        try:
            number = float(value)
        except (TypeError, ValueError):
            raise RuntimeError(
                "Embedding contains a non-numeric value."
            )

        if not math.isfinite(number):
            raise RuntimeError(
                "Embedding contains a non-finite value."
            )

        vector.append(number)

    if len(vector) != EMBEDDING_DIMENSIONS:
        raise RuntimeError(
            f"Expected {EMBEDDING_DIMENSIONS} embedding dimensions, "
            f"but received {len(vector)}."
        )

    if not any(value != 0.0 for value in vector):
        raise RuntimeError(
            "Embedding vector must not be all zeros."
        )

    return vector


def discover_available_models() -> dict:
    """
    List all models available to this API key.
    The SDK model iterator handles subsequent pages.
    """
    try:
        available_models = _call_with_retries(
            lambda: list(client.models.list())
        )

        generation_models = []
        embedding_models = []

        for model in available_models:
            name = getattr(model, "name", None)

            if not name:
                continue

            actions = getattr(model, "supported_actions", None)

            if actions is None:
                actions = getattr(
                    model,
                    "supported_generation_methods",
                    [],
                )

            if not actions:
                continue

            actions = [
                str(action).replace("_", "").lower()
                for action in actions
            ]

            if "generatecontent" in actions:
                generation_models.append(name)

            if "embedcontent" in actions:
                embedding_models.append(name)

        return {
            "generation_models": generation_models,
            "embedding_models": embedding_models,
        }

    except Exception as exc:
        raise RuntimeError(
            f"Gemini model discovery failed: {exc}"
        ) from exc


def _select_generation_model() -> str:
    configured = os.getenv("GEMINI_GENERATION_MODEL")

    available = discover_available_models()
    models = available["generation_models"]

    if configured:
        normalized = configured
        if not normalized.startswith("models/"):
            normalized = f"models/{normalized}"

        if normalized not in models:
            raise RuntimeError(
                f"Configured generation model {normalized} "
                "is not available to this API key."
            )

        return normalized

    for preferred in PREFERRED_GENERATION_MODELS:
        candidate = f"models/{preferred}"

        if candidate in models:
            return candidate

    if models:
        return models[0]

    raise RuntimeError(
        "No generation model supporting generateContent "
        "was found for this API key."
    )


def _select_embedding_model() -> str:
    configured = os.getenv("GEMINI_EMBEDDING_MODEL")

    available = discover_available_models()
    models = available["embedding_models"]

    if configured:
        normalized = configured
        if not normalized.startswith("models/"):
            normalized = f"models/{normalized}"

        if normalized not in models:
            raise RuntimeError(
                f"Configured embedding model {normalized} "
                "is not available to this API key."
            )

        return normalized

    preferred = [
        "models/gemini-embedding-001",
        "models/gemini-embedding-2-preview",
    ]

    for candidate in preferred:
        if candidate in models:
            return candidate

    if models:
        return models[0]

    raise RuntimeError(
        "No embedding model supporting embedContent "
        "was found for this API key."
    )


def generate_text(prompt: str) -> str:
    """Generate text using an available Gemini model."""
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    model = _select_generation_model()

    try:
        response = _call_with_retries(
            lambda: client.models.generate_content(
                model=model,
                contents=prompt,
            )
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty text response."
            )

        return response.text

    except Exception as exc:
        raise RuntimeError(
            f"Gemini text generation failed "
            f"using {model}: {exc}"
        ) from exc


def generate_embedding(text: str) -> list[float]:
    """Generate one validated text embedding."""
    if not text or not text.strip():
        raise ValueError("Text to embed cannot be empty.")

    model = _select_embedding_model()

    try:
        response = _call_with_retries(
            lambda: client.models.embed_content(
                model=model,
                contents=text,
                config=types.EmbedContentConfig(
                    output_dimensionality=EMBEDDING_DIMENSIONS,
                ),
            )
        )

        if not response.embeddings:
            raise RuntimeError("Gemini returned no embedding.")

        return _validate_embedding(
            response.embeddings[0].values
        )

    except Exception as exc:
        raise RuntimeError(
            f"Gemini embedding failed using {model}: {exc}"
        ) from exc


def generate_embeddings(
    texts: list[str],
) -> list[list[float]]:
    """Generate validated batch embeddings in input order."""
    if not texts:
        return []

    if any(not text or not text.strip() for text in texts):
        raise ValueError("Embedding texts cannot contain empty values.")

    model = _select_embedding_model()

    try:
        response = _call_with_retries(
            lambda: client.models.embed_content(
                model=model,
                contents=texts,
                config=types.EmbedContentConfig(
                    output_dimensionality=EMBEDDING_DIMENSIONS,
                ),
            )
        )

        if not response.embeddings:
            raise RuntimeError("Gemini returned no embeddings.")

        if len(response.embeddings) != len(texts):
            raise RuntimeError(
                "The number of returned embeddings does not "
                "match the number of input texts."
            )

        # The Gemini batch response preserves the input order.
        # Validate each returned vector without reordering it.
        return [
            _validate_embedding(embedding.values)
            for embedding in response.embeddings
        ]

    except Exception as exc:
        raise RuntimeError(
            f"Gemini batch embedding failed using {model}: {exc}"
        ) from exc
