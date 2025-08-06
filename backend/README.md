# Backend

## Features Implemented

- FastAPI server with modular routers
- Health check endpoint (`/health`)
- PDF upload, chunking, and in-memory DocNode registration (`/upload/document`)
- CSV upload, in-memory DBNode registration, and query endpoint (`/upload/csv`, `/db/query`)
- Dynamic node registry for DBNodes, DocNodes, and personas
- Query router endpoint (`/query`) with stubbed routing logic
- Persona selection endpoint (`/persona/select`)
- Automated tests for all endpoints (`tests/test_api.py`)

## How to Run

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Start the server:
   ```
   uvicorn main:app --reload
   ```
3. Open Swagger UI for testing:
   - http://127.0.0.1:8000/docs

## How to Test

- Run all automated tests:
  ```
  pytest
  ```
- Use Swagger UI to upload PDFs/CSVs and run queries.

## Notes
- All DocNodes and DBNodes are currently stored in memory (not persistent).
- For large datasets or production, integrate a real database (see code comments).
- Pinecone/vector DB and advanced persona logic are planned for future steps.
