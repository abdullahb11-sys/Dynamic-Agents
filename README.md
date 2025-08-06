# Dynamic Agentic Systems

## Overview
A complete AI-powered platform for intelligent querying across documents and databases, featuring dynamic AI persona selection, accurate responses with metadata tracing, and a modern web interface.

### Architecture
- **Backend:** Python (FastAPI, LangGraph, Pinecone, PostgreSQL)
- **Frontend:** React (Vite), Tailwind CSS, Ant Design, Axios

### Core Components
- Multi-Knowledge Base Integration (PDFs, CSV databases)
- AI Personas (Financial Analyst, Legal Advisor, General Assistant)
- Intelligent Query Routing & RAG (LangGraph)
- Mathematical Operations Node
- Real-time Query Suggestions
- Metadata & Query Tracing
- Modern 3-Panel Web Interface

### Folder Structure
- `/backend` — FastAPI server, LangGraph services, database operations
- `/frontend` — React application with modern UI components

---

## ✅ Completed Features

### Backend Core
- ✅ FastAPI server with CORS and health checks
- ✅ LLM integration (OpenAI, Anthropic with fallback)
- ✅ LangGraph workflow orchestration with specialized nodes
- ✅ Persona management system (Financial Analyst, Legal Advisor, General Assistant)
- ✅ Intelligent query routing and processing
- ✅ Document processing (PDF upload and parsing)
- ✅ CSV database integration with PostgreSQL
- ✅ Vector search with Pinecone and sentence transformers
- ✅ Mathematical operations microservice
- ✅ Database query handling and table management
- ✅ Dynamic query suggestions generation
- ✅ Comprehensive metadata and query tracing

### Frontend Core
- ✅ Modern React application with Vite
- ✅ Three-panel responsive layout (Left: Upload/Config, Center: Chat, Right: Metadata/Trace)
- ✅ File upload interface (PDF documents, CSV databases)
- ✅ Persona selection with visual indicators
- ✅ Real-time chat interface with message history
- ✅ Query suggestions display and interaction
- ✅ Metadata visualization panel
- ✅ Query trace visualization
- ✅ Loading states and error handling
- ✅ Modern UI with Tailwind CSS and Ant Design

### API Endpoints
- ✅ `GET /health` - Server health check
- ✅ `POST /query` - Main query endpoint with LangGraph processing
- ✅ `POST /persona/select` - Select AI persona
- ✅ `GET /persona/current` - Get current persona
- ✅ `GET /persona/available` - List available personas
- ✅ `POST /upload/document` - Upload PDF documents
- ✅ `POST /upload/csv` - Upload CSV files to PostgreSQL
- ✅ `GET /documents/list` - List uploaded documents
- ✅ `GET /db/tables` - List database tables
- ✅ `DELETE /db/clear` - Clear database tables
- ✅ `POST /vector/search` - Semantic document search

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL (optional, for database features)

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Set up environment variables:
```bash
cp env_template.txt .env
# Edit .env with your API keys:
# OPENAI_API_KEY=your-openai-api-key-here
# ANTHROPIC_API_KEY=your-anthropic-api-key-here
# PINECONE_API_KEY=your-pinecone-api-key-here
```

4. Start the FastAPI server:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

---

## 🧪 Testing

### Backend Testing
Run the test script to verify LLM integration:
```bash
cd backend
python test_llm_integration.py
```

### API Testing
Test the health endpoint:
```bash
curl http://localhost:8000/health
```

---

## 🎯 Usage

1. **Upload Documents**: Use the left panel to upload PDF documents or CSV files
2. **Select Persona**: Choose from Financial Analyst, Legal Advisor, or General Assistant
3. **Ask Questions**: Type queries in the chat interface
4. **View Insights**: Check the right panel for metadata and query traces
5. **Explore Suggestions**: Use the suggested queries to discover more insights

---

## 🔧 Configuration

### Environment Variables
- `OPENAI_API_KEY` - OpenAI API key for GPT models
- `ANTHROPIC_API_KEY` - Anthropic API key for Claude models  
- `PINECONE_API_KEY` - Pinecone API key for vector search
- `PINECONE_ENV` - Pinecone environment (default: us-east1-gcp)
- `HOST` - Server host (default: 0.0.0.0)
- `PORT` - Server port (default: 8000)
- `DEBUG` - Debug mode (default: True)

### Features
- **Auto-clear on startup**: Set `AUTO_CLEAR_ON_STARTUP=true` to clear uploaded data on server restart
- **CORS**: Configured for frontend integration at `http://localhost:5173`

---

## 🏗️ Architecture Details

### Backend Services
- **LangGraph Service**: Orchestrates query processing through specialized nodes
- **LLM Service**: Manages OpenAI and Anthropic API interactions
- **Vector Service**: Handles document embeddings and semantic search
- **Document Service**: Processes PDF uploads and extracts text
- **Database Service**: Manages PostgreSQL operations and CSV imports
- **Math Node**: Handles mathematical operations and calculations

### Frontend Components
- **App.jsx**: Main application with state management
- **LeftPanel.jsx**: File upload and configuration interface
- **ChatPanel.jsx**: Chat interface with message history and suggestions
- **RightPanel.jsx**: Metadata and query trace visualization

---

## 📝 License

This project is open source and available under the MIT License.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## 📞 Support

For issues and questions, please open an issue on the GitHub repository.
