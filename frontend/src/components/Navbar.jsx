import React from 'react';
import { 
  Brain, 
  Zap, 
  Settings, 
  HelpCircle, 
  Github, 
  Bell,
  Search
} from 'lucide-react';

const Navbar = ({ 
  selectedPersona, 
  selectedLLM, 
  uploadedDocs, 
  uploadedDBs
}) => {
  return (
    <header className="flex items-center justify-between p-4 border-b border-white/10" style={{ backgroundColor: '#161a1d', minHeight: 64 }}>
      <div className="flex items-center space-x-3">
        <div className="p-2" style={{ backgroundColor: '#ced4da' }}>
          <Brain size={24} style={{ color: '#161a1d' }} />
        </div>
        <div>
          <h1 className="text-lg font-bold text-gray-200 tracking-wide">Dynamic Agentic Systems</h1>
          <p className="text-xs text-gray-400 -mt-1">AI-Powered Intelligence</p>
        </div>
      </div>

      {/* Center Section - Status Indicators */}
      <div className="hidden md:flex items-center space-x-4">
        {/* Active Persona */}
        <div className="flex items-center space-x-2 px-3 py-1.5 rounded-lg" style={{ backgroundColor: 'rgba(255,255,255,0.07)' }}>
          <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
          <span className="text-sm font-medium text-gray-200">{selectedPersona}</span>
        </div>

        {/* LLM Provider */}
        <div className="flex items-center space-x-2 px-3 py-1.5 rounded-lg" style={{ backgroundColor: 'rgba(255,255,255,0.07)' }}>
          <Zap size={14} style={{ color: '#ced4da' }} />
          <span className="text-sm font-medium text-gray-200">{selectedLLM}</span>
        </div>

        {/* Document Count */}
        {uploadedDocs.length > 0 && (
          <div className="flex items-center space-x-2 px-3 py-1.5 rounded-lg" style={{ backgroundColor: 'rgba(255,255,255,0.07)' }}>
            <div className="w-2 h-2 bg-blue-400 rounded-full"></div>
            <span className="text-sm font-medium text-gray-200">
              {uploadedDocs.length} Doc{uploadedDocs.length !== 1 ? 's' : ''}
            </span>
          </div>
        )}

        {/* Database Count */}
        {uploadedDBs.length > 0 && (
          <div className="flex items-center space-x-2 px-3 py-1.5 rounded-lg" style={{ backgroundColor: 'rgba(255,255,255,0.07)' }}>
            <div className="w-2 h-2 bg-green-400 rounded-full"></div>
            <span className="text-sm font-medium text-gray-200">
              {uploadedDBs.length} DB{uploadedDBs.length !== 1 ? 's' : ''}
            </span>
          </div>
        )}
      </div>

      {/* Right Section - Actions */}
      <div className="flex items-center space-x-2">
        {/* Search */}
        <button className="p-2 rounded-lg hover:bg-white/10 transition-colors duration-200">
          <Search size={18} style={{ color: '#adb5bd' }} />
        </button>

        {/* Notifications */}
        <button className="p-2 rounded-lg hover:bg-white/10 transition-colors duration-200 relative">
          <Bell size={18} style={{ color: '#adb5bd' }} />
          <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full border-2 border-gray-900 animate-pulse"></div>
        </button>

        {/* Settings */}
        <button className="p-2 rounded-lg hover:bg-white/10 transition-colors duration-200">
          <Settings size={18} style={{ color: '#adb5bd' }} />
        </button>

        {/* Help */}
        <button className="p-2 rounded-lg hover:bg-white/10 transition-colors duration-200">
          <HelpCircle size={18} style={{ color: '#adb5bd' }} />
        </button>

        {/* GitHub */}
        <a 
          href="https://github.com" 
          target="_blank" 
          rel="noopener noreferrer"
          className="p-2 rounded-lg hover:bg-white/10 transition-colors duration-200"
        >
          <Github size={18} style={{ color: '#adb5bd' }} />
        </a>

        {/* User Avatar */}
        <div className="ml-2 p-1.5 rounded-lg transition-colors duration-200 hover:bg-gray-200 cursor-pointer" style={{ backgroundColor: '#ced4da' }}>
          <div className="w-6 h-6 rounded-md bg-white/20 flex items-center justify-center">
            <span className="text-xs font-bold" style={{ color: '#161a1d' }}>AI</span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Navbar; 