from fastapi import APIRouter, UploadFile, File, Query
from fastapi.responses import JSONResponse
from services.db_service import process_csv_upload, query_csv_data, db_tables
from services.node_registry import node_registry
from services.postgres_service import create_table_from_csv, run_sql_query, list_tables, drop_table
import os
import shutil

router = APIRouter()

@router.post("/upload/csv")
async def upload_csv(file: UploadFile = File(...), to_postgres: bool = Query(True)):
    if not file.filename:
        return JSONResponse({"status": "error", "error": "No filename provided"}, status_code=400)
    # Save file to disk
    file_path = os.path.join("uploaded_db", file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    if to_postgres:
        # Store in PostgreSQL
        table_name = os.path.splitext(file.filename)[0]
        result = create_table_from_csv(table_name, file_path)
    else:
        # Store in-memory
        result = process_csv_upload(file)
    return JSONResponse(result)

@router.post("/db/query")
def db_query(query: str, persona: str = Query(None), use_postgres: bool = Query(False)):
    if use_postgres:
        result = run_sql_query(query)
    else:
        result = query_csv_data(query)
    result["persona"] = persona
    return JSONResponse(result)

@router.get("/db/tables")
def list_loaded_tables(use_postgres: bool = Query(False)):
    if use_postgres:
        result = list_tables()
        return JSONResponse(result)
    tables = {name: list(df.columns) for name, df in db_tables.items()}
    return JSONResponse({"tables": tables})

@router.delete("/db/clear")
def clear_all_data(use_postgres: bool = Query(False)):
    """Clear all uploaded data"""
    try:
        if use_postgres:
            # Get all tables and drop them
            tables_result = list_tables()
            if tables_result.get("status") == "success":
                tables = tables_result.get("tables", [])
                for table in tables:
                    drop_table(table)
                return JSONResponse({"status": "success", "message": f"Cleared {len(tables)} PostgreSQL tables"})
            else:
                return JSONResponse({"status": "error", "error": "Failed to list tables"})
        else:
            # Clear in-memory tables
            global db_tables
            db_tables.clear()
            # Clear uploaded files
            if os.path.exists("uploaded_db"):
                shutil.rmtree("uploaded_db")
                os.makedirs("uploaded_db", exist_ok=True)
            return JSONResponse({"status": "success", "message": "Cleared all in-memory data and uploaded files"})
    except Exception as e:
        return JSONResponse({"status": "error", "error": str(e)})

@router.delete("/db/table/{table_name}")
def clear_specific_table(table_name: str, use_postgres: bool = Query(False)):
    """Clear a specific table"""
    try:
        if use_postgres:
            result = drop_table(table_name)
            return JSONResponse(result)
        else:
            if table_name in db_tables:
                del db_tables[table_name]
                return JSONResponse({"status": "success", "message": f"Cleared table '{table_name}'"})
            else:
                return JSONResponse({"status": "error", "error": f"Table '{table_name}' not found"})
    except Exception as e:
        return JSONResponse({"status": "error", "error": str(e)})
