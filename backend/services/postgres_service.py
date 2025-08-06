import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

load_dotenv()

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "dynamic_agents")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")

DATABASE_URL = f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

engine = create_engine(DATABASE_URL)

def create_table_from_csv(table_name: str, csv_path: str) -> dict:
    try:
        df = pd.read_csv(csv_path)
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        return {"status": "success", "table": table_name, "columns": list(df.columns), "rows": len(df)}
    except Exception as e:
        return {"status": "error", "error": str(e)}

def run_sql_query(sql: str) -> dict:
    try:
        with engine.connect() as conn:
            result = conn.execute(text(sql))
            if result.returns_rows:
                rows = [dict(row._mapping) for row in result]
                return {"status": "success", "result": rows}
            else:
                return {"status": "success", "result": "Query executed."}
    except SQLAlchemyError as e:
        return {"status": "error", "error": str(e)}

def list_tables() -> dict:
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'"))
            tables = [row[0] for row in result]
            return {"status": "success", "tables": tables}
    except SQLAlchemyError as e:
        return {"status": "error", "error": str(e)}

def drop_table(table_name: str) -> dict:
    """Drop a specific table"""
    try:
        with engine.connect() as conn:
            conn.execute(text(f'DROP TABLE IF EXISTS "{table_name}"'))
            conn.commit()
            return {"status": "success", "message": f"Table '{table_name}' dropped successfully"}
    except SQLAlchemyError as e:
        return {"status": "error", "error": str(e)} 