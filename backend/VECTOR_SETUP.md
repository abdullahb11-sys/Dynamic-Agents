# Vector Service Setup

## Environment Variables

Create a `.env` file in the backend directory with the following variables:

```env
# Pinecone Configuration
PINECONE_API_KEY=your-pinecone-api-key-here
PINECONE_ENV=us-east1-gcp

# Optional: OpenAI API Key (for future LLM integration)
OPENAI_API_KEY=your-openai-api-key-here

# Optional: Anthropic API Key (for future LLM integration)
ANTHROPIC_API_KEY=your-anthropic-api-key-here
```

## Pinecone Setup

1. Sign up for a Pinecone account at https://www.pinecone.io/
2. Create a new project
3. Get your API key from the console
4. Note your environment (e.g., us-east1-gcp)

## Features

### Document Indexing
- PDFs are automatically chunked and indexed when uploaded
- Each page becomes a searchable vector
- Metadata includes document name, page number, and text snippet

### Semantic Search
- Natural language queries against indexed documents
- Configurable result count (default: 3)
- Document filtering support
- Relevance scoring

### API Endpoints

#### Search Documents
```
GET /vector/search?query=your search query&top_k=3&doc_filter=document.pdf
```

#### Get Index Statistics
```
GET /vector/stats
```

#### Delete Document Vectors
```
DELETE /vector/document/document.pdf
```

## Usage Examples

1. Upload a PDF document:
   ```
   POST /upload/document
   ```

2. Search for content:
   ```
   GET /vector/search?query=What are the key requirements?
   ```

3. Query with persona:
   ```
   POST /query
   {
     "query": "What are the data breach clauses?",
     "persona": "Legal Advisor"
   }
   ```

## Troubleshooting

- If Pinecone is not configured, vector search will be disabled but other features will work
- Check logs for detailed error messages
- Ensure your Pinecone API key has the correct permissions 