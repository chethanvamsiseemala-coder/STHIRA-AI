
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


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

PREFERRED_GENERATION_MODELS = [
    "gemini-3.8-flash",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
]


def discover_available_models() -> dict:
    """
    List all models available to this API key.
    The SDK model iterator handles subsequent pages.
    """
    try:
        generation_models = []
        embedding_models = []

        for model in client.models.list():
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
        response = client.models.generate_content(
            model=model,
            contents=prompt,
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
    """Generate one text embedding."""
    if not text or not text.strip():
        raise ValueError("Text to embed cannot be empty.")

    model = _select_embedding_model()

    try:
        response = client.models.embed_content(
            model=model,
            contents=text,
            config=types.EmbedContentConfig(
                output_dimensionality=EMBEDDING_DIMENSIONS,
            ),
        )

        if not response.embeddings:
            raise RuntimeError("Gemini returned no embedding.")

        values = response.embeddings[0].values

        if not values:
            raise RuntimeError("Gemini returned an empty vector.")

        return list(values)

    except Exception as exc:
        raise RuntimeError(
            f"Gemini embedding failed using {model}: {exc}"
        ) from exc


def generate_embeddings(
    texts: list[str],
) -> list[list[float]]:
    """Generate embeddings for multiple text inputs."""
    if not texts:
        return []

    if any(not text or not text.strip() for text in texts):
        raise ValueError("Embedding texts cannot contain empty values.")

    model = _select_embedding_model()

    try:
        response = client.models.embed_content(
            model=model,
            contents=texts,
            config=types.EmbedContentConfig(
                output_dimensionality=EMBEDDING_DIMENSIONS,
            ),
        )

        if not response.embeddings:
            raise RuntimeError("Gemini returned no embeddings.")

        vectors = [
            list(embedding.values)
            for embedding in response.embeddings
        ]

        if len(vectors) != len(texts):
            raise RuntimeError(
                "The number of returned embeddings does not "
                "match the number of input texts."
            )

        return vectors

    except Exception as exc:
        raise RuntimeError(
            f"Gemini batch embedding failed using {model}: {exc}"
        ) from exc
