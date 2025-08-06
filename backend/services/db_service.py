import os
import pandas as pd
from fastapi import UploadFile
from typing import Dict, Any

DB_DIR = "uploaded_db"
os.makedirs(DB_DIR, exist_ok=True)

# In-memory store for loaded CSVs
db_tables = {}

def process_csv_upload(file: UploadFile) -> Dict[str, Any]:
    file_path = os.path.join(DB_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    try:
        df = pd.read_csv(file_path)
        db_tables[file.filename] = df
        return {"status": "success", "columns": list(df.columns), "rows": len(df)}
    except Exception as e:
        return {"status": "error", "error": str(e)}

def query_csv_data(query: str) -> Dict[str, Any]:
    # For demo: query format 'filename:SELECT col1,col2 WHERE col3>100'
    try:
        if ':' not in query:
            return {"error": "Query must be in format 'filename:SQL'"}
        filename, sql = query.split(':', 1)
        df = db_tables.get(filename)
        if df is None:
            return {"error": f"No table loaded for {filename}"}
        # Only support simple column selection for now
        if sql.strip().upper().startswith('SELECT'):
            cols = sql.strip()[6:].split('WHERE')[0].strip().split(',')
            cols = [c.strip() for c in cols if c.strip()]
            result = df[cols].head(10).to_dict(orient='records')
            return {"result": result}
        else:
            return {"error": "Only SELECT supported in demo"}
    except Exception as e:
        return {"error": str(e)}
