# services/math_node.py

import re
import pandas as pd
from services.db_service import db_tables
from typing import Optional
from services.postgres_service import list_tables, run_sql_query

def process_math_query(query: str, persona: Optional[str] = None):
    # Example query: 'file.csv:MA:column:window=3'
    # Parse for file, operation, column, and params
    pattern = r"([\w_.-]+):([A-Za-z]+):([\w_]+)(:window=(\d+))?"
    match = re.match(pattern, query.strip())
    if not match:
        return {"error": "Query must be in format file.csv:OPERATION:column[:window=N]", "persona": persona}
    filename, op, column, _, window = match.groups()

    # Check if table exists in PostgreSQL
    pg_tables = list_tables().get("tables", [])
    if filename in pg_tables:
        # Run math operation using SQL
        try:
            if op.upper() == "MA":
                window = int(window) if window else 3
                sql = f"SELECT AVG(sub.{column}) AS moving_average FROM (SELECT {column}, ROW_NUMBER() OVER () as rn FROM {filename}) sub WHERE sub.rn > (SELECT COUNT(*) FROM {filename}) - {window}"
                result = run_sql_query(sql)
                return {"result": result.get("result"), "operation": "moving_average", "window": window, "persona": persona}
            elif op.upper() == "MEAN":
                sql = f"SELECT AVG({column}) AS mean FROM {filename}"
                result = run_sql_query(sql)
                return {"result": result.get("result"), "operation": "mean", "persona": persona}
            elif op.upper() == "MAX":
                sql = f"SELECT MAX({column}) AS max FROM {filename}"
                result = run_sql_query(sql)
                return {"result": result.get("result"), "operation": "max", "persona": persona}
            elif op.upper() == "MIN":
                sql = f"SELECT MIN({column}) AS min FROM {filename}"
                result = run_sql_query(sql)
                return {"result": result.get("result"), "operation": "min", "persona": persona}
            else:
                return {"error": f"Unsupported operation '{op}'. Supported: MA, MEAN, MAX, MIN", "persona": persona}
        except Exception as e:
            return {"error": f"PostgreSQL math error: {str(e)}", "persona": persona}

    # Fallback to in-memory DataFrame
    if filename not in db_tables:
        return {"error": f"No table loaded for '{filename}'. Available: {list(db_tables.keys())}", "persona": persona}
    df = db_tables[filename]
    if column not in df.columns:
        return {"error": f"Column '{column}' not found in '{filename}'. Available: {list(df.columns)}", "persona": persona}
    try:
        if op.upper() == "MA":
            window = int(window) if window else 3
            ma = df[column].rolling(window=window).mean().tolist()
            return {"result": ma, "operation": "moving_average", "window": window, "persona": persona}
        elif op.upper() == "MEAN":
            mean = df[column].mean()
            return {"result": mean, "operation": "mean", "persona": persona}
        elif op.upper() == "MAX":
            maxv = df[column].max()
            return {"result": maxv, "operation": "max", "persona": persona}
        elif op.upper() == "MIN":
            minv = df[column].min()
            return {"result": minv, "operation": "min", "persona": persona}
        else:
            return {"error": f"Unsupported operation '{op}'. Supported: MA, MEAN, MAX, MIN", "persona": persona}
    except Exception as e:
        return {"error": f"Math error: {str(e)}", "persona": persona}
