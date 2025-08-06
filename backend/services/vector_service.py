import pinecone
import openai
from sentence_transformers import SentenceTransformer
import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import logging

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV", "us-east-1-aws")
PINECONE_INDEX = os.getenv("PINECONE_INDEX", "doc-chunks-openai")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
INDEX_NAME = PINECONE_INDEX

# Initialize Pinecone
pc = None
if PINECONE_API_KEY:
    try:
        pc = pinecone.Pinecone(api_key=PINECONE_API_KEY)
        logger.info(f"Pinecone initialized")
    except Exception as e:
        logger.error(f"Failed to initialize Pinecone: {e}")
else:
    logger.warning("PINECONE_API_KEY not found. Vector search will be disabled.")

# Initialize OpenAI client
openai_client = None
if OPENAI_API_KEY:
    try:
        openai_client = openai.OpenAI(api_key=OPENAI_API_KEY)
        logger.info("OpenAI client initialized for embeddings")
    except Exception as e:
        logger.error(f"Failed to initialize OpenAI client: {e}")

# Fallback MiniLM embedder
try:
    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    logger.info("Sentence transformer model loaded successfully")
except Exception as e:
    logger.error(f"Failed to load embedding model: {e}")
    embedder = None

def get_pinecone_index():
    """Get or create Pinecone index"""
    if not pc:
        return None
    
    try:
        # List existing indexes
        existing_indexes = [index.name for index in pc.list_indexes()]
        logger.info(f"Existing Pinecone indexes: {existing_indexes}")
        
        # Create index if it doesn't exist
        if INDEX_NAME not in existing_indexes:
            if not PINECONE_ENV:
                logger.error("PINECONE_ENV is not set in the environment variables. Please set it in your .env file.")
                raise ValueError("PINECONE_ENV is required to create a Pinecone index.")
            logger.info(f"Creating new Pinecone index: {INDEX_NAME} in env {PINECONE_ENV}")
            pc.create_index(
                name=INDEX_NAME, 
                dimension=1536,  # 1536 for OpenAI embeddings
                metric="cosine",
                spec=pinecone.PodSpec(environment=PINECONE_ENV)
            )
        
        # Get the index
        index = pc.Index(INDEX_NAME)
        logger.info(f"Successfully connected to Pinecone index: {INDEX_NAME}")
        return index
    except Exception as e:
        logger.error(f"Failed to get/create Pinecone index: {e}")
        return None

def embed_text(text: str) -> Optional[list]:
    """Embed a single text string using OpenAI or fallback to MiniLM"""
    if openai_client:
        try:
            response = openai_client.embeddings.create(
                model="text-embedding-ada-002",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"OpenAI embedding failed: {e}")
            # Fallback to MiniLM if OpenAI fails
    if embedder:
        try:
            embedding = embedder.encode(text)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"MiniLM embedding failed: {e}")
    return None

def embed_and_index_chunks(doc_name: str, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Index document chunks into Pinecone"""
    if not pc or not embedder:
        return {"error": "Pinecone or embedding model not available"}
    
    try:
        index = get_pinecone_index()
        if not index:
            return {"error": "Failed to get Pinecone index"}
        
        vectors = []
        for chunk in chunks:
            text = chunk.get("text", "")
            page = chunk.get("page", 0)
            
            if not text.strip():
                continue
            
            # Create metadata
            metadata = {
                "doc_name": doc_name,
                "page": page,
                "text": text[:1000],  # Store first 1000 chars in metadata
                "chunk_id": f"{doc_name}-{page}"
            }
            
            # Generate embedding
            embedding = embed_text(text)
            if embedding:
                vectors.append((f"{doc_name}-{page}", embedding, metadata))
        
        if vectors:
            # Upsert to Pinecone
            index.upsert(vectors=vectors)
            logger.info(f"Indexed {len(vectors)} chunks for document: {doc_name}")
            return {
                "status": "success", 
                "indexed_count": len(vectors),
                "doc_name": doc_name
            }
        else:
            return {"error": "No valid chunks to index"}
            
    except Exception as e:
        logger.error(f"Failed to index chunks: {e}")
        return {"error": f"Indexing failed: {str(e)}"}

def semantic_search(query: str, top_k: int = 3, doc_filter: Optional[str] = None) -> Dict[str, Any]:
    """Perform semantic search on indexed documents"""
    if not pc or not embedder:
        return {"error": "Pinecone or embedding model not available"}
    
    try:
        index = get_pinecone_index()
        if not index:
            return {"error": "Failed to get Pinecone index"}
        
        # Generate query embedding
        query_embedding = embed_text(query)
        if not query_embedding:
            return {"error": "Failed to embed query"}
        
        # Prepare query parameters
        query_params = {
            "vector": query_embedding,
            "top_k": top_k,
            "include_metadata": True
        }
        
        # Add document filter if specified
        if doc_filter:
            query_params["filter"] = {"doc_name": {"$eq": doc_filter}}
        
        # Perform search
        results = index.query(**query_params)
        
        # Format results
        formatted_results = []
        for match in results["matches"]: # type: ignore
            formatted_results.append({
                "id": match.id,
                "score": match.score,
                "metadata": match.metadata,
                "text": match.metadata.get("text", ""),
                "page": match.metadata.get("page", 0),
                "doc_name": match.metadata.get("doc_name", "")
            })
        
        logger.info(f"Semantic search returned {len(formatted_results)} results")
        return {
            "status": "success",
            "query": query,
            "results": formatted_results,
            "total_matches": len(formatted_results)
        }
        
    except Exception as e:
        logger.error(f"Semantic search failed: {e}")
        return {"error": f"Search failed: {str(e)}"}

def delete_document_chunks(doc_name: str) -> Dict[str, Any]:
    """Delete all chunks for a specific document"""
    if not pc:
        return {"error": "Pinecone not available"}
    
    try:
        index = get_pinecone_index()
        if not index:
            return {"error": "Failed to get Pinecone index"}
        
        # Delete chunks with document filter
        index.delete(filter={"doc_name": {"$eq": doc_name}})
        logger.info(f"Deleted all chunks for document: {doc_name}")
        return {"status": "success", "deleted_doc": doc_name}
        
    except Exception as e:
        logger.error(f"Failed to delete document chunks: {e}")
        return {"error": f"Deletion failed: {str(e)}"}

def clear_pinecone_index() -> Dict[str, Any]:
    """Delete all vectors from the Pinecone index."""
    if not pc:
        return {"error": "Pinecone not available"}
    try:
        index = get_pinecone_index()
        if not index:
            return {"error": "Failed to get Pinecone index"}
        index.delete(delete_all=True)
        logger.info(f"Cleared all vectors from Pinecone index: {INDEX_NAME}")
        return {"status": "success", "message": "All vectors deleted from Pinecone index."}
    except Exception as e:
        logger.error(f"Failed to clear Pinecone index: {e}")
        return {"error": f"Failed to clear Pinecone index: {str(e)}"}

def get_index_stats() -> Dict[str, Any]:
    """Get statistics about the vector index"""
    if not pc:
        return {"error": "Pinecone not available"}
    
    try:
        index = get_pinecone_index()
        if not index:
            return {"error": "Failed to get Pinecone index"}
        
        stats = index.describe_index_stats()
        return {
            "status": "success",
            "total_vector_count": stats.total_vector_count,
            "dimension": stats.dimension,
            "index_name": stats.name
        }
        
    except Exception as e:
        logger.error(f"Failed to get index stats: {e}")
        return {"error": f"Stats retrieval failed: {str(e)}"}
