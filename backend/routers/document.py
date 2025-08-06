from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse
import os
from services.document_service import process_document
from services.node_registry import node_registry

router = APIRouter()

PREVIEW_DIR = os.path.join("uploaded_docs", "previews")

@router.post("/upload/document")
async def upload_document(file: UploadFile = File(...)):
    result = process_document(file)
    return JSONResponse(result)

@router.get("/document/preview/{doc_name}/{page}")
def get_pdf_page_image(doc_name: str, page: int):
    # Sanitize input
    safe_doc = os.path.basename(doc_name)
    img_path = os.path.join("uploaded_docs", "previews", f"{safe_doc}_page_{page}.png")
    if not os.path.exists(img_path):
        return JSONResponse({"error": "Image not found"}, status_code=404)
    return FileResponse(img_path, media_type="image/png")

@router.get("/preview/{image_name}")
def get_pdf_preview_image(image_name: str):
    """Serve a PDF page preview image by filename."""
    image_path = os.path.join(PREVIEW_DIR, image_name)
    if not os.path.exists(image_path):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(image_path, media_type="image/png")

@router.get("/documents/list")
def list_loaded_documents():
    """List all loaded documents (PDFs) and their metadata."""
    docs = []
    for doc_name, chunks in node_registry.doc_nodes.items():
        docs.append({
            "doc_name": doc_name,
            "num_chunks": len(chunks),
            "pages": [chunk["page"] for chunk in chunks],
            "has_images": any("image_path" in chunk for chunk in chunks)
        })
    return JSONResponse({"documents": docs})
