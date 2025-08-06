from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import logging
from services.llm_service import llm_service, LLMResponse
from services.router_node import route_query
from services.math_node import process_math_query
from services.vector_service import semantic_search
import re
import dateutil.parser
import os
import glob
import json
import pandas as pd

logger = logging.getLogger(__name__)

class AgentState(BaseModel):
    query: str
    persona: str
    context: str = ""
    response: Optional[str] = None
    suggested_queries: List[str] = []
    confidence: float = 0.8
    query_type: Optional[str] = None
    metadata: Dict[str, Any] = {}
    query_trace: List[str] = []

class LangGraphService:
    def __init__(self):
        self.available_personas = ["Financial Analyst", "Legal Advisor", "General Assistant"]
    
    async def persona_selector(self, state: AgentState) -> AgentState:
        """Select and validate persona"""
        if not state.persona or state.persona not in self.available_personas:
            state.persona = "General Assistant"
        
        logger.info(f"Selected persona: {state.persona}")
        return state
    
    @staticmethod
    def normalize_colname(name: str) -> str:
        return name.lower().replace(' ', '').replace('_', '')

    def extract_filters(self, query: str, columns: list) -> dict:
        """Extract column-value filters from the query string, only for columns that exist in the table (normalized)."""
        filters = {}
        query_lower = query.lower()
        stopwords = set([
            'in', 'on', 'at', 'of', 'for', 'by', 'with', 'to', 'from', 'and', 'or', 'is', 'was', 'were', 'be', 'been', 'show', 'give', 'find', 'get', 'the', 'a', 'an', 'as', 'that', 'this', 'these', 'those', 'which', 'who', 'whom', 'whose', 'what', 'when', 'where', 'why', 'how', 'do', 'does', 'did', 'can', 'could', 'should', 'would', 'will', 'shall', 'may', 'might', 'must', 'not', 'but', 'if', 'then', 'else', 'than', 'so', 'such', 'also', 'just', 'only', 'even', 'still', 'yet', 'already', 'always', 'never', 'sometimes', 'often', 'usually', 'again', 'more', 'most', 'less', 'least', 'much', 'many', 'some', 'any', 'all', 'no', 'none', 'each', 'every', 'either', 'neither', 'both', 'few', 'several', 'one', 'two', 'three', 'first', 'second', 'next', 'last', 'before', 'after', 'during', 'until', 'while', 'since', 'because', 'through', 'over', 'under', 'above', 'below', 'up', 'down', 'out', 'off', 'about', 'around', 'among', 'between', 'into', 'onto', 'upon', 'across', 'behind', 'beside', 'beyond', 'within', 'without', 'per', 'via', 'plus', 'minus', 'vs', 'versus', 'etc', 'etc.'
        ])
        # Build normalized column map
        norm_col_map = {self.normalize_colname(c): c for c in columns}
        # Only extract year/month if those columns exist (normalized)
        if 'year' in norm_col_map:
            year_match = re.search(r'(19|20)\d{2}', query_lower)
            if year_match:
                filters[norm_col_map['year']] = year_match.group(0)
        if 'month' in norm_col_map:
            month_names = [
                'january', 'february', 'march', 'april', 'may', 'june',
                'july', 'august', 'september', 'october', 'november', 'december',
                'jan', 'feb', 'mar', 'apr', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'
            ]
            for m in month_names:
                if m in query_lower:
                    filters[norm_col_map['month']] = m
                    break
        # Generic column-value extraction (e.g., Sector Technology, Exchange NYSE)
        for norm_col, orig_col in norm_col_map.items():
            # Look for 'col value' or 'col is value' (normalized)
            match = re.search(rf'{re.escape(norm_col)} (is |= )?(\w+)', self.normalize_colname(query_lower))
            if match:
                value = match.group(2)
                if value and value not in stopwords:
                    filters[orig_col] = value
        return filters
    
    async def query_router(self, state: AgentState) -> AgentState:
        """Route query to appropriate handler using LLM-driven classification first."""
        # Gather available documents
        from services.node_registry import node_registry
        doc_list = list(node_registry.doc_nodes.keys())
        doc_str = ', '.join(doc_list) if doc_list else 'None'
        # Gather available tables and columns
        from services.postgres_service import list_tables, run_sql_query
        table_info = []
        tables = list_tables().get('tables', [])
        for table in tables:
            col_sql = f'SELECT * FROM "{table}" LIMIT 1'
            col_result = run_sql_query(col_sql)
            if col_result.get('status') == 'success' and col_result.get('result'):
                columns = list(col_result['result'][0].keys())
            else:
                columns = []
            table_info.append(f"{table}: [{', '.join(columns)}]")
        table_str = ', '.join(table_info) if table_info else 'None'
        # LLM-driven routing with detailed prompt
        routing_prompt = (
            "You are an expert at classifying user queries for a multi-modal AI system. The system can answer questions using:\n"
            "- Unstructured documents (PDFs, text, etc.)\n"
            "- Structured data (CSV/database tables)\n"
            "- Mathematical/statistical operations on structured data\n\n"
            "Your task is to classify each user query as one of:\n"
            "- 'document': The user is asking about the content of a document, PDF, or unstructured text.\n"
            "- 'database': The user is asking about structured data, tables, or SQL-like queries.\n"
            "- 'math': The user is asking for a calculation, average, sum, min, max, moving average, or similar operation on structured data.\n\n"
            f"Available Data:\n- Documents: [{doc_str}]\n- Tables: [{table_str}]\n\n"
            "Instructions:\n"
            "- If the query is about the content, meaning, or facts from a document, classify as 'document'.\n"
            "- If the query is about retrieving rows, filtering, or searching structured data (tables/CSVs), classify as 'database'.\n"
            "- If the query is about performing a calculation (mean, sum, max, min, moving average, etc.) on a column of a table, classify as 'math'.\n"
            "- If the query could fit more than one category, choose the most specific (math > database > document).\n"
            "- If the query is ambiguous, use the available data context to make the best choice.\n\n"
            "Examples:\n"
            "1. Query: 'What is the summary of Abdullah.pdf?'\n   Classification: 'document'\n"
            "2. Query: 'Show me all rows in stock_data where Symbol is MSFT'\n   Classification: 'database'\n"
            "3. Query: 'What was the average closing price of AAPL in 2024?'\n   Classification: 'math'\n"
            "4. Query: 'What is the moving average of the High column for MSFT in June 2024?'\n   Classification: 'math'\n"
            "5. Query: 'What does the contract say about termination?'\n   Classification: 'document'\n"
            "6. Query: 'List all companies in the stock_data table with a market cap over 1 trillion'\n   Classification: 'database'\n"
            "7. Query: 'What was the highest price for TSLA in December 2023?'\n   Classification: 'math'\n\n"
            "Output:\nReturn a JSON object with a single field:\n{ 'type': 'math' } or { 'type': 'database' } or { 'type': 'document' }\n\n"
            f"User Query: {state.query}"
        )
        llm_route = await llm_service.query_openai(routing_prompt, persona="General Assistant")
        
        query_type = None
        if llm_route and hasattr(llm_route, 'content'):
            try:
                parsed = json.loads(llm_route.content)
                if 'type' in parsed and parsed['type'] in ['math', 'database', 'document']:
                    query_type = parsed['type']
            except Exception:
                pass
        # Fallback to keyword rules if LLM fails
        if not query_type:
            query_lower = state.query.lower()
            math_keywords = ["calculate", "average", "sum", "mean", "moving average", "trend", "ma", "max", "min"]
            db_keywords = ["table", "data", "csv", "database", "select", "query", "stock", "price"]
            if any(keyword in query_lower for keyword in math_keywords):
                query_type = "math"
            elif any(keyword in query_lower for keyword in db_keywords):
                query_type = "database"
            else:
                query_type = "document"
        state.query_type = query_type
        # LLM-driven parsing for math queries
        if state.query_type == "math":
            # Try LLM-driven parsing first
            llm_parsed = await llm_service.parse_query(state.query)
            if llm_parsed and (llm_parsed.get("operation") or llm_parsed.get("column")):
                op = llm_parsed.get("operation")
                # Map synonyms to supported operations
                op_map = {
                    "average": "mean",
                    "mean": "mean",
                    "moving average": "ma",
                    "ma": "ma",
                    "max": "max",
                    "min": "min",
                    "sum": "sum"
                }
                if op:
                    op = op_map.get(op.lower(), op)
                col = llm_parsed.get("column")
                filters = llm_parsed.get("filters", {})
                state.metadata["math_op"] = op
                state.metadata["column"] = col.title() if col else None
                state.metadata["filters"] = filters
                # Table selection logic (use stock filter if present)
                from services.postgres_service import list_tables, run_sql_query
                available_tables = list_tables().get("tables", [])
                stock = filters.get("stock") or filters.get("Stock")
                table_name = None
                if stock:
                    table_name = stock.upper()
                    if table_name not in available_tables:
                        matching_tables = [t for t in available_tables if stock.upper() in t.upper()]
                        if matching_tables:
                            table_name = matching_tables[0]
                        else:
                            state.metadata["table"] = None
                            state.metadata["error"] = f"Stock '{stock}' not found. Available tables: {available_tables}"
                            return state
                else:
                    if available_tables:
                        table_name = available_tables[-1]
                        state.metadata["note"] = f"No stock specified, using '{table_name}'. Available: {available_tables}"
                    else:
                        state.metadata["table"] = None
                        state.metadata["error"] = "No tables available. Please upload a CSV file first."
                        return state
                # Get columns for the table
                col_sql = f'SELECT * FROM "{table_name}" LIMIT 1'
                col_result = run_sql_query(col_sql)
                if col_result.get("status") == "success" and col_result.get("result"):
                    columns = list(col_result["result"][0].keys())
                else:
                    columns = []
                # Normalize column name for matching
                norm_col_map = {self.normalize_colname(c): c for c in columns}
                col = llm_parsed.get("column")
                if col is not None:
                    norm_col = self.normalize_colname(str(col))
                    real_col = norm_col_map.get(norm_col, str(col).title())
                else:
                    norm_col = None
                    real_col = None
                state.metadata["table"] = table_name
                # If LLM didn't extract filters, fall back to rule-based
                if not filters:
                    filters = self.extract_filters(state.query, columns)
                    state.metadata["filters"] = filters
                return state
            # Fallback: Rule-based parsing (fully generic)
            # Dynamically build regex for columns in the table
            from services.postgres_service import list_tables, run_sql_query
            available_tables = list_tables().get("tables", [])
            table_name = available_tables[-1] if available_tables else None
            columns = []
            if table_name:
                col_sql = f'SELECT * FROM "{table_name}" LIMIT 1'
                col_result = run_sql_query(col_sql)
                if col_result.get("status") == "success" and col_result.get("result"):
                    columns = list(col_result["result"][0].keys())
            # Build regex for all normalized columns
            norm_col_map = {self.normalize_colname(c): c for c in columns}
            col_regex = "|".join([re.escape(nc) for nc in norm_col_map.keys()])
            op_regex = "mean|average|max|min|sum|moving average"
            pattern = rf"(?P<op>{op_regex})[\s\w]*?(?P<col>{col_regex})"
            match = re.search(pattern, self.normalize_colname(state.query))
            if match:
                op = match.group("op")
                norm_col = match.group("col")
                op_map = {
                    "average": "mean",
                    "mean": "mean",
                    "moving average": "ma",
                    "ma": "ma",
                    "max": "max",
                    "min": "min",
                    "sum": "sum"
                }
                if op:
                    op = op_map.get(op, op)
                real_col = norm_col_map.get(norm_col, None)
                state.metadata["math_op"] = op
                state.metadata["column"] = real_col
                state.metadata["table"] = table_name
                filters = self.extract_filters(state.query, columns)
                state.metadata["filters"] = filters
                return state
        logger.info(f"Query routed to: {state.query_type}")
        return state
    
    async def context_gatherer(self, state: AgentState) -> AgentState:
        """Gather relevant context based on query type"""
        if state.query_type == "document":
            # Try semantic search for document context
            try:
                search_result = semantic_search(state.query, top_k=5)
                if search_result.get("results"):
                    context_parts = []
                    for result in search_result["results"][:5]:
                        context_parts.append(f"Document: {result['doc_name']}, Page: {result['page']}\n{result['text'][:300]}")
                    state.context = "\n\n".join(context_parts)
            except Exception as e:
                logger.warning(f"Failed to gather document context: {e}")
        
        elif state.query_type == "database":
            # Add database context if available
            from services.db_service import db_tables
            if db_tables:
                table_names = list(db_tables.keys())
                state.context = f"Available tables: {', '.join(table_names)}"
        
        return state
    
    async def query_processor(self, state: AgentState) -> AgentState:
        """Process query based on type"""
        try:
            from services.llm_service import llm_service
            from services.postgres_service import list_tables, run_sql_query
            from services.db_service import db_tables
            logger.info(f"[DEBUG] query_processor called with query_type: {state.query_type}, query: {state.query}")
            if state.query_type == "database":
                # Special handling for company list queries
                company_list_phrases = [
                    "company list", "list of companies", "company names", "list companies", "companyname", "company name"
                ]
                if any(phrase in state.query.lower() for phrase in company_list_phrases):
                    # Use the most recent table (filtered or original)
                    tables = list_tables().get('tables', [])
                    table_name = '_filtered' if '_filtered' in tables else (tables[-1] if tables else None)
                    if not table_name:
                        state.response = "No table available to extract company names."
                        return state
                    # Get columns for the table
                    col_sql = f'SELECT * FROM "{table_name}" LIMIT 1'
                    col_result = run_sql_query(col_sql)
                    if col_result.get("status") == "success" and col_result.get("result"):
                        columns = list(col_result["result"][0].keys())
                    else:
                        columns = []
                    # Find the company column using normalization
                    norm_col_map = {self.normalize_colname(c): c for c in columns}
                    company_col = None
                    for norm, orig in norm_col_map.items():
                        if "company" in norm:
                            company_col = orig
                            break
                    if not company_col:
                        state.response = f"No company column found in table '{table_name}'. Available: {columns}"
                        return state
                    # Query for distinct company names
                    sql = f'SELECT DISTINCT "{company_col}" FROM "{table_name}" LIMIT 10'
                    result = run_sql_query(sql)
                    company_names = [row[company_col] for row in result.get("result", []) if company_col in row]
                    if not company_names:
                        state.response = f"No company names found in table '{table_name}'."
                        return state
                    # Provide preview to LLM
                    preview = "\n".join(company_names)
                    context = (
                        f"You are a {state.persona}. The user asked: '{state.query}'.\n"
                        f"Here are some company names from the dataset:\n{preview}\n"
                        "List the company names or answer the user's question using the above data."
                    )
                    llm_response = await llm_service.process_query(
                        state.query, state.persona, context, query_type=state.query_type or 'document'
                    )
                    state.response = llm_response.content
                    state.metadata = {"company_names": company_names}
                    # Generate 3 suggested queries using SuggestionNode
                    state.suggested_queries = await llm_service.generate_suggested_queries_llm(
                        state.query, state.response, state.persona
                    )
                    return state
            if state.query_type == "math":
                # If parsed metadata is present, build and run the math node query
                if "math_op" in state.metadata and "column" in state.metadata and "table" in state.metadata:
                    table = state.metadata["table"]
                    column = state.metadata["column"]
                    op = state.metadata["math_op"]
                    filters = state.metadata.get("filters", {})
                    # Get columns for the table
                    col_sql = f'SELECT * FROM "{table}" LIMIT 1'
                    col_result = run_sql_query(col_sql)
                    if col_result.get("status") == "success" and col_result.get("result"):
                        columns = list(col_result["result"][0].keys())
                    else:
                        columns = []
                    # Build dynamic WHERE clause
                    where_clauses = []
                    for k, v in filters.items():
                        # Normalize for date/year/month logic
                        norm_col = self.normalize_colname(k)
                        if norm_col in [self.normalize_colname(c) for c in columns]:
                            real_col = [c for c in columns if self.normalize_colname(c) == norm_col][0]
                        else:
                            real_col = k
                        if norm_col == "year":
                            date_col = next((c for c in columns if "date" in c.lower()), None)
                            if date_col:
                                where_clauses.append(f'"{date_col}" LIKE \'{v}%\'')
                        elif norm_col == "month":
                            date_col = next((c for c in columns if "date" in c.lower()), None)
                            if date_col:
                                try:
                                    month_num = dateutil.parser.parse(v).month
                                    month_str = f"{month_num:02d}"
                                    where_clauses.append(f'"{date_col}" LIKE \'%-{month_str}-%\'')
                                except Exception:
                                    pass
                        else:
                            where_clauses.append(f'"{real_col}" = \'{v}\'')
                    where_sql = f'WHERE {' AND '.join(where_clauses)}' if where_clauses else ''
                    sql = f'SELECT * FROM "{table}" {where_sql}'
                    logger.info(f"Running SQL: {sql}")
                    result = run_sql_query(sql)
                    rows = result.get("result", [])
                    
                    if not rows:
                        state.response = f"No data found for table '{table}' with filters {filters}."
                        return state
                    df = pd.DataFrame(rows)
                    logger.info(f"DataFrame columns: {list(df.columns)}; Rows: {len(df)}")
                    db_tables["_filtered"] = df
                    # Case-insensitive, normalized column check
                    df_columns_norm = {self.normalize_colname(c): c for c in df.columns}
                    col_norm = self.normalize_colname(column)
                    if col_norm not in df_columns_norm:
                        state.response = f"Column '{column}' not found in table '{table}'. Available: {list(df.columns)}"
                        return state
                    real_col = df_columns_norm[col_norm]
                    math_query = f"_filtered:{op.upper()}:{real_col}"
                    math_result = process_math_query(math_query, state.persona)
                    # Summarize context for LLM
                    preview = df.head(5).to_string(index=False)
                    context = (
                        f"You are a {state.persona}. The user asked: '{state.query}'.\n"
                        f"Here are the first 5 rows of the filtered data from table '{table}' with filters {filters}:\n{preview}\n"
                        f"The {op} of {real_col} with filters {filters} is: {math_result.get('result')}.\n"
                        "Provide a clear, concise, natural language answer and explain what this result means."
                    )
                    llm_response = await llm_service.process_query(
                        state.query, state.persona, context, query_type=state.query_type or 'document'
                    )
                    state.response = llm_response.content
                    state.metadata = math_result
                    # Generate 3 suggested queries using SuggestionNode
                    state.suggested_queries = await llm_service.generate_suggested_queries_llm(
                        state.query, state.response, state.persona
                    )
                    return state
                # Fallback: run math node as before
                math_result = process_math_query(state.query, state.persona)
                if "error" not in math_result:
                    state.response = f"Mathematical Analysis:\n{math_result.get('result', 'No result')}"
                    state.metadata = {"operation": math_result.get("operation"), "window": math_result.get("window")}
                else:
                    state.response = f"Math Error: {math_result['error']}"
                # Set confidence to 0.0 for math queries (all code paths)
                state.confidence = 0.0
                return state
            elif state.query_type == "database":
                # LLM-powered NL-to-SQL translation
                tables = list_tables().get('tables', [])
                table_info = []
                for table in tables:
                    col_sql = f'SELECT * FROM "{table}" LIMIT 1'
                    col_result = run_sql_query(col_sql)
                    if col_result.get('status') == 'success' and col_result.get('result'):
                        columns = list(col_result['result'][0].keys())
                    else:
                        columns = []
                    table_info.append(f"{table}: [{', '.join(columns)}]")
                table_str = ', '.join(table_info) if table_info else 'None'
                nl2sql_prompt = (
                    "You are an expert at translating natural language questions into SQL queries for the following tables. "
                    f"Tables: {table_str}\n"
                    "Given a user query, output ONLY the query in the format: db:table:SELECT ...\n"
                    "For example, for 'give me the list of companies from my dataset', output: db:data:SELECT Company FROM data\n"
                    f"User Query: {state.query}"
                )
                llm_sql = await llm_service.query_openai(nl2sql_prompt, persona=state.persona)
                db_query = state.query
                if llm_sql and hasattr(llm_sql, 'content') and llm_sql.content.strip().startswith('db:'):
                    db_query = llm_sql.content.strip()
                db_result = route_query(db_query, state.persona)
                # Set confidence to 0.0 for database queries (all code paths)
                state.confidence = 0.0
                if "error" not in db_result:
                    context = str(db_result.get("result", ""))
                    llm_response = await llm_service.process_query(
                        state.query, state.persona, context, query_type=state.query_type or 'document'
                    )
                    state.response = llm_response.content
                    # Generate 3 suggested queries using SuggestionNode
                    state.suggested_queries = await llm_service.generate_suggested_queries_llm(
                        state.query, state.response, state.persona
                    )
                else:
                    state.response = f"Database Error: {db_result['error']}"
                return state
            elif state.query_type == "document":
                doc_result = route_query(f"doc:{state.query}", state.persona)
                results = doc_result.get("results", []) if "error" not in doc_result else []
                logger.info(f"[DEBUG] doc_result results: {results}")
                if "error" not in doc_result:
                    if results:
                        # Set confidence to top result's relevance_score (from router_node.py)
                        state.confidence = results[0].get('relevance_score', 0.8)
                        # Format context for LLM with better structure
                        context_parts = []
                        for i, result in enumerate(results[:5], 1):
                            doc_name = result.get('doc_name', 'Unknown Document')
                            page = result.get('page', 'Unknown Page')
                            text = result.get('text', '')[:500]  # Limit text length
                            context_parts.append(f"Source {i}: {doc_name} (Page {page})\n{text}")
                        # Always set metadata.source and metadata.page to top result
                        state.metadata['source'] = results[0].get('doc_name', None)
                        state.metadata['page'] = results[0].get('page', None)
                        # Robust image_path selection with debug logging
                        image_path = results[0].get('image_path', None)
                        print(f"[PREVIEW DEBUG] Initial image_path from result: {image_path}")
                        if image_path:
                            full_image_path = os.path.join('uploaded_docs', image_path)
                            print(f"[PREVIEW DEBUG] Checking existence of: {full_image_path}")
                            if not os.path.exists(full_image_path):
                                # Fallback: use first available page preview if exists
                                doc_name = results[0].get('doc_name', None)
                                fallback_path = None
                                if doc_name:
                                    for i in range(1, 11):  # Try first 10 pages
                                        candidate = f'uploaded_docs/previews/{doc_name}_page_{i}.png'
                                        print(f"[PREVIEW DEBUG] Fallback check: {candidate}")
                                        if os.path.exists(candidate):
                                            fallback_path = f'previews/{doc_name}_page_{i}.png'
                                            print(f"[PREVIEW DEBUG] Fallback found: {fallback_path}")
                                            break
                                image_path = fallback_path
                        print(f"[PREVIEW DEBUG] Final image_path selected: {image_path}")
                        state.metadata['image_path'] = image_path
                        context = (
                            f"You are a {state.persona}. The user asked: '{state.query}'.\n"
                            f"Here are the relevant document excerpts:\n\n" + 
                            "\n\n---\n\n".join(context_parts) + 
                            "\n\nProvide a clear, concise answer based only on the information provided above. "
                            "Cite specific sources when possible."
                        )
                        llm_response = await llm_service.process_query(
                            state.query, state.persona, context, query_type=state.query_type or 'document'
                        )
                        state.response = llm_response.content
                        # Generate 3 suggested queries using SuggestionNode
                        state.suggested_queries = await llm_service.generate_suggested_queries_llm(
                            state.query, state.response, state.persona
                        )
                    else:
                        logger.warning(f"[DEBUG] No results found for document query: {state.query}")
                        state.response = "No relevant documents found."
                else:
                    state.response = f"Document Error: {doc_result['error']}"
                return state
            else:
                logger.info(f"Context sent to LLM for query '{state.query}':\n{state.context}")
                llm_response = await llm_service.process_query(
                    state.query, 
                    state.persona, 
                    state.context,
                    query_type=state.query_type or 'document'
                )
                state.response = llm_response.content
                # Generate 3 suggested queries using SuggestionNode
                state.suggested_queries = await llm_service.generate_suggested_queries_llm(
                    state.query, state.response, state.persona
                )
                state.confidence = llm_response.confidence
        except Exception as e:
            logger.error(f"Query processing error: {e}")
            state.response = f"Error processing query: {str(e)}"
        return state
    
    async def response_formatter(self, state: AgentState) -> AgentState:
        """Format final response with metadata"""
        if not state.response:
            state.response = "No response generated."
        # Guarantee confidence is 0.0 for non-document queries
        if state.query_type != "document":
            state.confidence = 0.0
        # Add metadata
        state.metadata.update({
            "persona": state.persona,
            "query_type": state.query_type,
            "confidence": state.confidence
        })
        return state
    
    async def process_query(self, query: str, persona: str = "General Assistant") -> Dict[str, Any]:
        """Main entry point for processing queries through LangGraph workflow"""
        # Initialize state
        state = AgentState(
            query=query,
            persona=persona
        )
        logger.info(f"[PERSONA DEBUG] process_query called with persona: {persona}")
        state.query_trace.append("RouterNode")
        # Execute workflow
        try:
            state = await self.persona_selector(state)
            state = await self.query_router(state)
            if state.query_type == "database":
                state.query_trace.append("DBNode")
            if state.query_type == "math":
                state.query_trace.append("MathNode")
            state = await self.context_gatherer(state)
            state = await self.query_processor(state)
            state.query_trace.append("AnswerFormatter")
            state = await self.response_formatter(state)
            return {
                "response": state.response,
                "suggested_queries": state.suggested_queries,
                "persona": state.persona,
                "confidence": state.confidence,
                "metadata": state.metadata,
                "query_type": state.query_type,
                "query_trace": state.query_trace
            }
        except Exception as e:
            logger.error(f"LangGraph workflow error: {e}")
            return {
                "response": f"Error in processing: {str(e)}",
                "suggested_queries": [],
                "persona": persona,
                "confidence": 0.0,
                "metadata": {"error": str(e)},
                "query_type": "error",
                "query_trace": state.query_trace
            }

# Global LangGraph service instance
langgraph_service = LangGraphService()