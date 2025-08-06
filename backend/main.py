from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from routers.document import router as document_router
from routers.persona import router as persona_router
from routers.query import router as query_router
from routers.db import router as db_router
from routers.vector import router as vector_router
import os
import shutil

app = FastAPI()

# Serve uploaded_docs (and previews) as static files
app.mount("/uploaded_docs", StaticFiles(directory="uploaded_docs"), name="uploaded_docs")

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(document_router)
app.include_router(persona_router)
app.include_router(query_router)
app.include_router(db_router)
app.include_router(vector_router)

@app.on_event("startup")
async def startup_event():
    """Clear uploaded data on server startup (optional)"""
    AUTO_CLEAR_ON_STARTUP = os.getenv("AUTO_CLEAR_ON_STARTUP", "false").lower() == "true"
    
    if AUTO_CLEAR_ON_STARTUP:
        print("🔄 Auto-clearing uploaded data on startup...")
        # Clear uploaded files
        if os.path.exists("uploaded_db"):
            shutil.rmtree("uploaded_db")
            os.makedirs("uploaded_db", exist_ok=True)
        if os.path.exists("uploaded_docs"):
            shutil.rmtree("uploaded_docs")
            os.makedirs("uploaded_docs", exist_ok=True)
            os.makedirs(os.path.join("uploaded_docs", "previews"), exist_ok=True)
        print("✅ Data cleared on startup")
    else:
        print("📁 Keeping existing data on startup")

@app.get("/health")
def health_check():
    return {"status": "ok"}
