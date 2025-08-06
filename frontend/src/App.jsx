import React, { useState, useEffect } from 'react';
import LeftPanel from './components/LeftPanel';
import ChatPanel from './components/ChatPanel';
import RightPanel from './components/RightPanel';
import Navbar from './components/Navbar';
import './App.css';
import axios from 'axios';

const llmList = [
  { name: 'OpenAI', color: 'yellow' },
];

const BACKEND_URL = "http://localhost:8000";

function App() {
  const [selectedPersona, setSelectedPersona] = useState('General Assistant');
  const [personaList, setPersonaList] = useState([
    { name: 'Financial Analyst', color: 'indigo' },
    { name: 'Legal Advisor', color: 'green' },
    { name: 'General Assistant', color: 'indigo' },
  ]);
  const [selectedLLM, setSelectedLLM] = useState('OpenAI');
  const [uploadedDocs, setUploadedDocs] = useState([]);
  const [uploadedDBs, setUploadedDBs] = useState(['stock_prices_2024']);
  const [messages, setMessages] = useState([
    { sender: 'ai', text: 'How can I help you today?' }
  ]);
  const [metadata, setMetadata] = useState({});
  const [queryTrace, setQueryTrace] = useState([]);
  const [suggestedQueries, setSuggestedQueries] = useState([]);
  const [loading, setLoading] = useState(false);
  const [docLoading, setDocLoading] = useState(false);

  // Fetch document list from backend
  useEffect(() => {
    axios.get(`${BACKEND_URL}/documents/list`)
      .then(res => {
        if (res.data.documents) {
          setUploadedDocs(res.data.documents.map(doc => doc.doc_name));
        }
      })
      .catch(() => setUploadedDocs([]));
  }, []);

  // On mount, clear all tables in PostgreSQL, then fetch table list
  useEffect(() => {
    axios.delete(`${BACKEND_URL}/db/clear?use_postgres=true`)
      .then(() => {
        axios.get(`${BACKEND_URL}/db/tables?use_postgres=true`)
          .then(res => {
            const data = res.data;
            if (data.tables) {
              if (Array.isArray(data.tables)) {
                setUploadedDBs(data.tables);
              } else if (typeof data.tables === 'object') {
                setUploadedDBs(Object.keys(data.tables));
              }
            }
          })
          .catch(() => setUploadedDBs([]));
      });
  }, []);

  // On mount, fetch current persona and available personas
  useEffect(() => {
    axios.get(`${BACKEND_URL}/persona/current`).then(res => {
      if (res.data.current_persona) setSelectedPersona(res.data.current_persona);
    });
    axios.get(`${BACKEND_URL}/persona/available`).then(res => {
      if (res.data.personas) setPersonaList(res.data.personas.map(p => ({ name: p, color: 'indigo' })));
    });
  }, []);

  // Persona selection handler
  const handlePersonaSelect = (persona) => {
    setSelectedPersona(persona);
    axios.post(`${BACKEND_URL}/persona/select`, null, { params: { persona } });
  };

  // File upload handler
  const handleFileUpload = (file, type) => {
    if (file && type === 'pdf') {
      setDocLoading(true);
      const formData = new FormData();
      formData.append('file', file);
      axios.post(`${BACKEND_URL}/upload/document`, formData)
        .then(() => {
          // Refresh document list after upload
          axios.get(`${BACKEND_URL}/documents/list`)
            .then(res => {
              if (res.data.documents) {
                setUploadedDocs(res.data.documents.map(doc => doc.doc_name));
              }
              setDocLoading(false);
            })
            .catch(() => setDocLoading(false));
        })
        .catch(() => setDocLoading(false));
    } else if (file && type === 'csv') {
      const formData = new FormData();
      formData.append('file', file);
      axios.post(`${BACKEND_URL}/upload/csv?to_postgres=true`, formData)
        .then(() => {
          // Refresh table list after upload
          axios.get(`${BACKEND_URL}/db/tables?use_postgres=true`)
            .then(res => {
              const data = res.data;
              if (data.tables) {
                if (Array.isArray(data.tables)) {
                  setUploadedDBs(data.tables);
                } else if (typeof data.tables === 'object') {
                  setUploadedDBs(Object.keys(data.tables));
                }
              }
            });
        });
    }
  };

  // Chat send handler
  const handleSend = (text) => {
    if (text.trim()) {
      setMessages((prev) => [...prev, { sender: 'user', text }]);
      setLoading(true);
      // Send query to backend with persona
      axios.post(`${BACKEND_URL}/query`, {
        query: text,
        persona: selectedPersona
      }).then(res => {
        if (res.data && res.data.response) {
          setMessages(prev => [...prev, { sender: 'ai', text: res.data.response }]);
        }
        setMetadata(res.data && res.data.metadata ? res.data.metadata : {});
        setSuggestedQueries(res.data && res.data.suggested_queries ? res.data.suggested_queries : []);
        setQueryTrace(res.data && res.data.query_trace ? res.data.query_trace : []);
        setLoading(false);
      }).catch(() => {
        setLoading(false);
      });
    }
  };

  return (
    <div className="flex flex-col min-h-screen" style={{ backgroundColor: '#161a1d' }}>
      <Navbar
        selectedPersona={selectedPersona}
        selectedLLM={selectedLLM}
        uploadedDocs={uploadedDocs}
        uploadedDBs={uploadedDBs}
      />
      <div className="flex flex-1 mt-4 px-4 pb-4 gap-4" style={{ minHeight: 0 }}>
        <LeftPanel
          personas={personaList}
          selectedPersona={selectedPersona}
          setSelectedPersona={handlePersonaSelect}
          llms={llmList}
          selectedLLM={selectedLLM}
          setSelectedLLM={setSelectedLLM}
          uploadedDocs={uploadedDocs}
          uploadedDBs={uploadedDBs}
          onFileUpload={handleFileUpload}
          docLoading={docLoading}
        />
        <div className="flex-1 min-w-0" style={{ backgroundColor: '#161a1d' }}>
          <ChatPanel
            messages={messages}
            onSend={handleSend}
            selectedPersona={selectedPersona}
            selectedLLM={selectedLLM}
            suggestedQueries={suggestedQueries}
            loading={loading}
          />
        </div>
        <RightPanel metadata={metadata} queryTrace={queryTrace} />
      </div>
    </div>
  );
}

export default App;
