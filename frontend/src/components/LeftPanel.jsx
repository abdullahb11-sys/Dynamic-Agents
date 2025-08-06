import React, { useRef, useState } from 'react';
import { UploadCloud, FileText, Database, Bot, Sparkles, ChevronDown, Loader2, X } from 'lucide-react';

  const LeftPanel = ({
  personas,
  selectedPersona,
  setSelectedPersona,
  llms,
  selectedLLM,
  setSelectedLLM,
  uploadedDocs,
  uploadedDBs,
  onFileUpload,
  docLoading,
}) => {
  const pdfInputRef = useRef();
  const csvInputRef = useRef();
  const [uploadOpen, setUploadOpen] = useState(false);

  const handleFileChange = (e, type) => {
    if (e.target.files && e.target.files[0]) {
      console.log('Uploading file:', e.target.files[0], 'Type:', type); // Debug log
      onFileUpload(e.target.files[0], type);
    }
  };

  return (
    <aside className="h-full w-full border border-neutral-700 shadow-2xl rounded-2xl flex flex-col p-6 min-w-[260px] max-w-xs text-gray-100 overflow-y-auto backdrop-blur-sm" style={{ backgroundColor: '#343a40', boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)' }}>

      
              <div className="mb-8">
          <h2 className="text-xs font-bold text-gray-300 mb-3 tracking-widest uppercase">Knowledge Base</h2>
          <div className="relative mb-3">
          <button
            className="flex items-center w-full px-3 py-2.5 rounded-lg shadow-md transition-all duration-200 hover:shadow-lg hover:bg-gray-200"
            style={{ backgroundColor: '#ced4da', color: '#161a1d' }}
            onClick={() => setUploadOpen((v) => !v)}
            type="button"
          >
            <UploadCloud className="mr-2" size={18} style={{ color: '#161a1d' }} />
            Upload Source
            <ChevronDown size={16} className={`ml-auto transition-transform duration-200 ${uploadOpen ? 'rotate-180' : ''}`} style={{ color: '#161a1d' }} />
          </button>
                      {uploadOpen && (
              <div className="absolute left-0 right-0 mt-2 z-10 border border-white/20 rounded-lg shadow-xl p-2 flex flex-col space-y-1" style={{ backgroundColor: '#ced4da', color: '#161a1d', boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)' }}>
                <label className="flex items-center px-3 py-2 rounded cursor-pointer transition-colors duration-200 hover:bg-gray-200" style={{ color: '#161a1d' }}>
                  <UploadCloud size={16} className="mr-2" style={{ color: '#161a1d' }} /> Upload PDF
                  <input
                    type="file"
                    className="hidden"
                    onChange={e => handleFileChange(e, 'pdf')}
                    accept=".pdf"
                  />
                </label>
                <label className="flex items-center px-3 py-2 rounded cursor-pointer transition-colors duration-200 hover:bg-gray-200" style={{ color: '#161a1d' }}>
                  <UploadCloud size={16} className="mr-2" style={{ color: '#161a1d' }} /> Upload CSV/DB
                  <input
                    type="file"
                    className="hidden"
                    onChange={e => handleFileChange(e, 'csv')}
                    accept=".csv,.db,.sqlite"
                  />
                </label>
              </div>
            )}
        </div>
        <div className="mb-4">
          <h3 className="text-xs text-gray-400 mb-2 font-medium">Documents</h3>
          <ul className="space-y-1.5">
            {docLoading && (
              <li className="flex items-center px-2 py-1 rounded text-sm text-gray-400 animate-pulse">
                <Loader2 size={16} className="mr-2 animate-spin" /> Loading document...
              </li>
            )}
            {uploadedDocs.map((doc) => (
              <li key={doc} className="flex items-center px-3 py-2 rounded-lg hover:bg-white/10 cursor-pointer transition-colors duration-200">
                <FileText size={16} className="mr-2 text-gray-400" /> 
                <span className="text-sm truncate">{doc}</span>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h3 className="text-xs text-gray-400 mb-2 font-medium">Databases</h3>
          <ul className="space-y-1.5">
            {uploadedDBs.map((db) => (
              <li key={db} className="flex items-center px-3 py-2 rounded-lg hover:bg-white/10 cursor-pointer transition-colors duration-200">
                <Database size={16} className="mr-2 text-gray-400" /> 
                <span className="text-sm truncate">{db}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
      <div className="mb-8">
        <h2 className="text-xs font-bold text-gray-300 mb-3 tracking-widest uppercase">Personas</h2>
        <div className="space-y-2.5">
          {personas.map((p) => (
            <button
              key={p.name}
              className={`flex items-center w-full px-3 py-2.5 rounded-lg transition-all duration-300 font-medium shadow-sm ${selectedPersona === p.name ? 'shadow-md' : 'hover:bg-white/10 hover:shadow-sm'}`}
              style={selectedPersona === p.name ? { backgroundColor: '#ced4da', color: '#161a1d', border: '2px solid #adb5bd' } : { backgroundColor: 'rgba(255,255,255,0.07)', color: '#f8f9fa', border: '2px solid transparent' }}
              onClick={() => setSelectedPersona(p.name)}
            >
              <Bot size={18} className="mr-2 transition-colors duration-300" style={{ color: selectedPersona === p.name ? '#161a1d' : '#adb5bd' }} /> 
              {p.name}
            </button>
          ))}
          </div>
          </div>
      <div>
        <h2 className="text-xs font-bold text-gray-300 mb-3 tracking-widest uppercase">LLM Provider</h2>
        <div className="flex space-x-2">
          {llms.map((llm) => (
            <button
              key={llm.name}
              className={`flex items-center px-2 py-1 rounded transition-all duration-300 text-xs shadow-sm ${selectedLLM === llm.name ? '' : 'hover:bg-white/10'}`}
              style={selectedLLM === llm.name ? { backgroundColor: '#ced4da', color: '#161a1d', border: '2px solid #adb5bd' } : { backgroundColor: 'rgba(255,255,255,0.07)', color: '#f8f9fa', border: '2px solid transparent' }}
              onClick={() => setSelectedLLM(llm.name)}
            >
              <Sparkles size={14} className="mr-1 transition-colors duration-300" style={{ color: selectedLLM === llm.name ? '#161a1d' : '#adb5bd' }} /> 
              {llm.name}
            </button>
          ))}
          </div>
    </div>
    </aside>
  );
};

export default LeftPanel; 