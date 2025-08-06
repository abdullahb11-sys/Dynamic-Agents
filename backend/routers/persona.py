from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from services.node_registry import node_registry
from services.langgraph_service import langgraph_service
from services.llm_service import llm_service
from typing import Optional

router = APIRouter()

# Store selected persona globally for now (can be improved per user/session)
selected_persona = {"name": "General Assistant"}

@router.post("/persona/select")
def select_persona(persona: str):
    selected_persona["name"] = persona
    node_registry.add_persona(persona, {"active": True})
    return JSONResponse({"selected_persona": persona})

@router.get("/persona/current")
def get_current_persona():
    return JSONResponse({"current_persona": selected_persona["name"]})

@router.get("/persona/available")
def get_available_personas():
    return JSONResponse({"personas": langgraph_service.available_personas})

@router.get("/suggested-queries/")
def get_suggested_queries(
    query: str = Query("", description="Current user query"),
    persona: str = Query("General Assistant", description="Persona name"),
    context: Optional[str] = Query(None, description="Optional context")
):
    """Return suggested follow-up queries for a given query/persona/context."""
    # Use the LLMService's suggestion logic
    suggestions = llm_service.generate_suggested_queries(query, "", persona)
    return JSONResponse({"suggested_queries": suggestions})
