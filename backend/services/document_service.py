import os
from typing import Dict, Any, List
from fastapi import UploadFile
from PyPDF2 import PdfReader, errors as pdf_errors
import pymupdf  # Use pymupdf instead of fitz
import csv
from services.node_registry import node_registry
from services.vector_service import embed_and_index_chunks
import logging
import re
import time

logger = logging.getLogger(__name__)

UPLOAD_DIR = "uploaded_docs"
PREVIEW_DIR = os.path.join(UPLOAD_DIR, "previews")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

def save_upload(file: UploadFile) -> str:
    import shutil
    from services.vector_service import clear_pinecone_index
    # Clear Pinecone index before saving new file, with retry logic
    pinecone_attempts = 3
    pinecone_delay = 1  # seconds
    for attempt in range(pinecone_attempts):
        pinecone_result = clear_pinecone_index()
        if pinecone_result.get("status") == "success":
            break
        logger.warning(f"Pinecone clear attempt {attempt+1} failed: {pinecone_result}")
        time.sleep(pinecone_delay)
    # Before saving the new file, clear all existing chunks and previews (but not the folders themselves)
    for folder in [UPLOAD_DIR, PREVIEW_DIR]:
        if not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
        for filename in os.listdir(folder):
            file_path = os.path.join(folder, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                logger.warning(f'Failed to delete {file_path}: {e}')
        # Ensure folder still exists after deletion
        if not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file.filename or "unknown")
    try:
        with open(file_path, "wb") as f:
            f.write(file.file.read())
    except Exception as e:
        logger.error(f"Failed to save uploaded file: {e}")
        raise RuntimeError(f"Failed to save uploaded file: {e}")
    return file_path

def chunk_pdf(file_path: str) -> List[Dict[str, Any]]:
    try:
        reader = PdfReader(file_path)
        doc = pymupdf.open(file_path)
        chunks = []
        doc_name = os.path.basename(file_path)
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            # Clean up text: replace multiple newlines with spaces, join lines
            cleaned_text = re.sub(r"\s*\n+\s*", " ", text).strip()
            if cleaned_text:  # Only add non-empty chunks
                # Render page image with PyMuPDF
                page_img_path = os.path.join(PREVIEW_DIR, f"{doc_name}_page_{i+1}.png")
                if not os.path.exists(page_img_path):
                    page_obj = doc.load_page(i)
                    if hasattr(page_obj, 'get_pixmap'):
                        pix = page_obj.get_pixmap(dpi=150)
                    else:
                        pix = page_obj.getPixmap(dpi=150)
                    pix.save(page_img_path)
                chunks.append({
                    "doc_name": doc_name,
                    "page": i+1,
                    "text": cleaned_text,
                    "image_path": f"previews/{doc_name}_page_{i+1}.png"
                })
        logger.info(f"Extracted {len(chunks)} chunks from PDF: {os.path.basename(file_path)}")
        return chunks
    except pdf_errors.PdfReadError as e:
        logger.error(f"PDF parsing failed: {str(e)}")
        return []
    except Exception as e:
        logger.error(f"Unknown PDF error: {str(e)}")
        return []

def extract_pdf_text(file_path: str) -> Dict[str, Any]:
    chunks = chunk_pdf(file_path)
    
    if not chunks:
        return {"error": "No valid chunks extracted from PDF"}
    
    doc_name = os.path.basename(file_path)
    
    # Clear all registered doc nodes before adding the new one
    node_registry.doc_nodes.clear()
    # Register as DocNode (in-memory storage)
    node_registry.add_doc_node(doc_name, chunks)
    
    # Index chunks in vector database
    vector_result = embed_and_index_chunks(doc_name, chunks)
    
    return {
        "type": "pdf", 
        "chunks": chunks,
        "vector_indexing": vector_result,
        "doc_name": doc_name,
        "total_chunks": len(chunks)
    }

def extract_csv_data(file_path: str) -> Dict[str, Any]:
    try:
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            rows = list(reader)
        return {"type": "csv", "rows": rows}
    except Exception as e:
        return {"error": f"CSV parsing failed: {str(e)}"}

def process_document(file: UploadFile) -> Dict[str, Any]:
    if not file.filename:
        return {"error": "No filename provided"}
    try:
        file_path = save_upload(file)
        filename = file.filename.lower()
        if filename.endswith(".pdf"):
            return extract_pdf_text(file_path)
        elif filename.endswith(".csv"):
            return extract_csv_data(file_path)
        else:
            return {"error": "Unsupported file type"}
    except Exception as e:
        logger.error(f"Document processing error: {e}")
        return {"error": f"Document processing error: {e}"}
