import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
app = FastAPI(title="STHIRA AI", version="0.1.0")
origins = os.getenv("FRONTEND_ORIGINS", "http://localhost:5173")
app.add_middleware(CORSMiddleware, allow_origins=[o.strip().rstrip("/") for o in origins.split(",") if o.strip()], allow_methods=["GET","POST","PATCH","DELETE"], allow_headers=["Authorization","Content-Type"])

@app.get("/api/v1/health")
def health():
    return {"service":"STHIRA AI","status":"ok","round":1}

# ==========================================
# STHIRA AI - AUTHENTICATION ROUTES
# ==========================================

from app.api.auth import router as auth_router

app.include_router(
    auth_router,
    prefix="/api/v1",
)

# ==========================================
# STHIRA AI - USER PROFILE ROUTES
# ==========================================

from app.api.profile import router as profile_router

app.include_router(
    profile_router,
    prefix="/api/v1",
)

# ==========================================
# STHIRA AI - PROPERTY MANAGEMENT ROUTES
# ==========================================

from app.api.properties import router as properties_router

app.include_router(
    properties_router,
    prefix="/api/v1",
)

# ==========================================
# STHIRA AI - INVESTIGATION ROUTES
# ==========================================

from app.api.investigations import (
    router as investigations_router,
)

app.include_router(
    investigations_router,
    prefix="/api/v1",
)
from app.api.documents import router as documents_router
app.include_router(documents_router, prefix="/api/v1")

from app.api.document_reads import router as document_reads_router
app.include_router(document_reads_router, prefix="/api/v1")

from app.api.processing import router as processing_router
app.include_router(processing_router, prefix="/api/v1")

from app.api.document_chat import router as document_chat_router
app.include_router(document_chat_router, prefix="/api/v1")

from app.api.review33 import router as review33_router
app.include_router(review33_router, prefix="/api/v1")

from app.api.report34 import router as report34_router
app.include_router(report34_router, prefix="/api/v1")

from app.api.district_lookup import router as district_router
app.include_router(district_router, prefix="/api/v1")

from app.api.general_query import router as general_query_router
app.include_router(general_query_router, prefix="/api/v1")
