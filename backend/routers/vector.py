from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from services.vector_service import semantic_search, get_index_stats, delete_document_chunks
from typing import Optional

router = APIRouter()

@router.get("/vector/search")
async def search_documents(
    query: str = Query(..., description="Search query"),
    top_k: int = Query(3, description="Number of results to return"),
    doc_filter: Optional[str] = Query(None, description="Filter by document name")
):
    """Perform semantic search on indexed documents"""
    result = semantic_search(query, top_k=top_k, doc_filter=doc_filter)
    return JSONResponse(result)

@router.get("/vector/stats")
async def get_vector_stats():
    """Get statistics about the vector index"""
    result = get_index_stats()
    return JSONResponse(result)

@router.delete("/vector/document/{doc_name}")
async def delete_document_vectors(doc_name: str):
    """Delete all vector embeddings for a specific document"""
    result = delete_document_chunks(doc_name)
    return JSONResponse(result) 