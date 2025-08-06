from services.node_registry import node_registry
from services.db_service import process_csv_upload, query_csv_data
from services.document_service import process_document
from services.math_node import process_math_query
from services.vector_service import semantic_search
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# This is a stub for the RouterNode logic
# In the future, this will use intent classification and registry lookups

def route_query(query: str, persona: Optional[str] = None):
    # Improved routing logic with better error messages
    persona_info = None
    if persona:
        persona_info = node_registry.get_persona(persona)
    
    query_lower = query.lower()
    
    if query_lower.startswith("db:"):
        return handle_db_query(query, persona)
    elif query_lower.startswith("doc:"):
        return handle_doc_query(query, persona)
    elif query_lower.startswith("math:"):
        return handle_math_query(query, persona)
    else:
        # Try to auto-detect query type
        return auto_route_query(query, persona)

def handle_db_query(query: str, persona: Optional[str] = None):
    """Handle database queries"""
    db_query = query[3:]
    # Defensive: check for at least one colon
    if ':' not in db_query:
        return {"error": "Query must be in format db:filename:SELECT ...", "persona": persona}
    filename = db_query.split(':', 1)[0]
    # Check if table is loaded
    from services.db_service import db_tables
    if filename not in db_tables:
        return {"error": f"No table loaded for '{filename}'. Available: {list(db_tables.keys())}", "persona": persona}
    result = query_csv_data(db_query)
    result["persona"] = persona
    return result

def handle_doc_query(query: str, persona: Optional[str] = None):
    """Handle document queries using semantic search"""
    doc_query = query[4:]
    
    # Check if it's a specific page query (legacy format)
    if ':' in doc_query and doc_query.split(':', 1)[1].lower().startswith("page="):
        return handle_legacy_page_query(query, persona)
    
    # Use semantic search for natural language queries
    try:
        search_result = semantic_search(doc_query, top_k=3)
        
        if "error" in search_result:
            return {"error": search_result["error"], "persona": persona}
        
        if not search_result.get("results"):
            return {"error": "No relevant documents found for your query", "persona": persona}
        
        # Format results for response
        formatted_results = []
        for result in search_result["results"]:
            doc_name = result["doc_name"]
            page = result["page"]
            # Look up the chunk in the in-memory doc node to get the exact image_path
            doc_chunks = node_registry.get_doc_node(doc_name)
            chunk = next((c for c in doc_chunks if c['page'] == page), None) if doc_chunks else None
            image_path = chunk['image_path'] if chunk and 'image_path' in chunk else f"previews/{doc_name}_page_{page}.png"
            formatted_results.append({
                "doc_name": doc_name,
                "page": page,
                "text": result["text"][:500] + "..." if len(result["text"]) > 500 else result["text"],
                "relevance_score": result["score"],
                "image_path": image_path
            })
        
        return {
            "type": "semantic_search",
            "query": doc_query,
            "results": formatted_results,
            "total_matches": len(formatted_results),
            "persona": persona
        }
        
    except Exception as e:
        logger.error(f"Semantic search failed: {e}")
        return {"error": f"Document search failed: {str(e)}", "persona": persona}

def handle_legacy_page_query(query: str, persona: Optional[str] = None):
    """Handle legacy page-based document queries"""
    doc_query = query[4:]
    if ':' not in doc_query:
        return {"error": "Query must be in format doc:filename:page=number", "persona": persona}
    filename, page_part = doc_query.split(':', 1)
    doc_chunks = node_registry.get_doc_node(filename)
    if not doc_chunks:
        return {"error": f"No document loaded for '{filename}'. Available: {list(node_registry.doc_nodes.keys())}", "persona": persona}
    # Parse page number
    if page_part.lower().startswith("page="):
        try:
            page_num = int(page_part[5:])
            for chunk in doc_chunks:
                if chunk["page"] == page_num:
                    return {"filename": filename, "page": page_num, "text": chunk["text"], "persona": persona}
            return {"error": f"Page {page_num} not found in '{filename}'", "persona": persona}
        except Exception as e:
            return {"error": f"Invalid page number: {str(e)}", "persona": persona}
    else:
        return {"error": "Only page-based queries supported: doc:filename:page=number", "persona": persona}

def handle_math_query(query: str, persona: Optional[str] = None):
    """Handle mathematical operations"""
    math_query = query[5:]
    return process_math_query(math_query, persona)

def auto_route_query(query: str, persona: Optional[str] = None):
    """Auto-detect query type based on content"""
    query_lower = query.lower()
    
    # Check for mathematical keywords
    math_keywords = ["calculate", "average", "sum", "mean", "moving average", "trend", "ma", "max", "min"]
    if any(keyword in query_lower for keyword in math_keywords):
        return handle_math_query(f"math:{query}", persona)
    
    # Check for database keywords
    db_keywords = ["table", "data", "csv", "database", "select", "query"]
    if any(keyword in query_lower for keyword in db_keywords):
        # Try to find a loaded table
        from services.db_service import db_tables
        if db_tables:
            # Use the first available table
            table_name = list(db_tables.keys())[0]
            return handle_db_query(f"db:{table_name}:SELECT *", persona)
        else:
            return {"error": "No database tables loaded. Please upload a CSV file first.", "persona": persona}
    
    # Default to document search
    return handle_doc_query(f"doc:{query}", persona)
