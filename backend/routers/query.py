from fastapi import APIRouter
from fastapi.responses import JSONResponse
from typing import Optional
from services.langgraph_service import langgraph_service
from pydantic import BaseModel

router = APIRouter()

class QueryRequest(BaseModel):
    query: str
    persona: str = "General Assistant"

@router.post("/query")
async def query_kb(request: QueryRequest):
    result = await langgraph_service.process_query(request.query, request.persona)
    return JSONResponse(result)
