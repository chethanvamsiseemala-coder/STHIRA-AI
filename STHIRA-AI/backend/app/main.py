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
