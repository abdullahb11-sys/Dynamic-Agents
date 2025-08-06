#!/usr/bin/env python3
"""
Test script for LLM integration
Run this to test the new LangGraph and LLM services
"""

import asyncio
import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from services.langgraph_service import langgraph_service
from services.llm_service import llm_service

async def test_llm_integration():
    """Test the LLM integration"""
    print("Testing LLM Integration...")
    print("=" * 50)
    
    # Test 1: Basic query processing
    print("\n1. Testing basic query processing...")
    result = await langgraph_service.process_query(
        "What is the current market trend for technology stocks?",
        "Financial Analyst"
    )
    print(f"Response: {result['response'][:200]}...")
    print(f"Persona: {result['persona']}")
    print(f"Suggested queries: {result['suggested_queries']}")
    
    # Test 2: Math query
    print("\n2. Testing math query...")
    result = await langgraph_service.process_query(
        "calculate the moving average",
        "Financial Analyst"
    )
    print(f"Response: {result['response'][:200]}...")
    print(f"Query type: {result['query_type']}")
    
    # Test 3: General query
    print("\n3. Testing general query...")
    result = await langgraph_service.process_query(
        "Explain the benefits of cloud computing",
        "General Assistant"
    )
    print(f"Response: {result['response'][:200]}...")
    print(f"Confidence: {result['confidence']}")
    
    print("\n" + "=" * 50)
    print("LLM Integration Test Complete!")

if __name__ == "__main__":
    asyncio.run(test_llm_integration()) 