#!/usr/bin/env python3
"""
Test script for data management functionality
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_data_management():
    print("🧪 Testing Data Management Features...")
    
    # 1. Check initial state
    print("\n1. Checking initial tables...")
    response = requests.get(f"{BASE_URL}/db/tables?use_postgres=true")
    print(f"Initial tables: {response.json()}")
    
    # 2. Upload a test CSV (you'll need to create this)
    print("\n2. Testing CSV upload...")
    # This would require an actual CSV file
    # response = requests.post(f"{BASE_URL}/upload/csv?to_postgres=true", files={"file": open("test.csv", "rb")})
    # print(f"Upload result: {response.json()}")
    
    # 3. Test table listing
    print("\n3. Testing table listing...")
    response = requests.get(f"{BASE_URL}/db/tables?use_postgres=true")
    print(f"Available tables: {response.json()}")
    
    # 4. Test clear specific table
    print("\n4. Testing clear specific table...")
    response = requests.delete(f"{BASE_URL}/db/table/test_table?use_postgres=true")
    print(f"Clear specific table result: {response.json()}")
    
    # 5. Test clear all data
    print("\n5. Testing clear all data...")
    response = requests.delete(f"{BASE_URL}/db/clear?use_postgres=true")
    print(f"Clear all data result: {response.json()}")
    
    # 6. Test health check
    print("\n6. Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health check: {response.json()}")
    
    print("\n✅ Data management tests completed!")

def test_query_routing():
    print("\n🧪 Testing Query Routing...")
    
    # Test queries with different stock specifications
    test_queries = [
        "MSFT average Volume in 2001",
        "average Volume in 2001", 
        "AAPL max High in 2020",
        "What is the mean Close price?"
    ]
    
    for query in test_queries:
        print(f"\nTesting query: '{query}'")
        response = requests.post(
            f"{BASE_URL}/query",
            json={"query": query, "persona": "Financial Analyst"}
        )
        result = response.json()
        print(f"Response: {result.get('response', 'No response')[:100]}...")
        print(f"Metadata: {result.get('metadata', {})}")

if __name__ == "__main__":
    print("🚀 Starting Dynamic Agentic Systems Tests...")
    
    # Wait for server to be ready
    print("⏳ Waiting for server to start...")
    time.sleep(2)
    
    try:
        test_data_management()
        test_query_routing()
        print("\n🎉 All tests completed successfully!")
    except requests.exceptions.ConnectionError:
        print("❌ Server not running. Start with: uvicorn main:app --reload")
    except Exception as e:
        print(f"❌ Test failed: {e}") 