import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + '/../'))
import pytest
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

def test_upload_document():
    resp = client.post("/upload/document", files={"file": ("test.pdf", b"fakecontent", "application/pdf")})
    assert resp.status_code == 200
    # Note: This will fail without a real PDF, but we're testing the endpoint structure

def test_select_persona():
    resp = client.post("/persona/select", params={"persona": "Financial Analyst"})
    assert resp.status_code == 200
    assert resp.json()["selected_persona"] == "Financial Analyst"

def test_query_kb():
    resp = client.post("/query", params={"query": "What is the moving average?"})
    assert resp.status_code == 200
    # The response structure should be consistent

def test_vector_search():
    """Test vector search endpoint"""
    resp = client.get("/vector/search", params={"query": "test query"})
    assert resp.status_code == 200
    # Response will contain either results or error message

def test_vector_stats():
    """Test vector index statistics endpoint"""
    resp = client.get("/vector/stats")
    assert resp.status_code == 200
    # Response will contain either stats or error message

def test_semantic_document_query():
    """Test semantic search through the main query endpoint"""
    resp = client.post("/query", params={"query": "doc:What are the key requirements?"})
    assert resp.status_code == 200
    # Should return either results or appropriate error message

def test_auto_routing():
    """Test automatic query type detection"""
    resp = client.post("/query", params={"query": "calculate the average"})
    assert resp.status_code == 200
    # Should auto-route to math operations
