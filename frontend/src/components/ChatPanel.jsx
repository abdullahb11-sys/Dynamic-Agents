import React, { useRef, useEffect, useState } from 'react';
import { Send, Lightbulb, User, Bot } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

const ChatPanel = ({ messages, onSend, selectedPersona, selectedLLM, suggestedQueries, loading }) => {
  const [input, setInput] = useState('');
  const chatEndRef = useRef();

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim()) {
      onSend(input);
      setInput('');
    }
  };

  const handleSuggestionClick = (s) => {
    onSend(s);
    setInput('');
  };

  return (
    <section className="h-full flex flex-col border border-neutral-700 shadow-2xl rounded-2xl px-8 py-6 text-gray-100 overflow-hidden backdrop-blur-sm" style={{ backgroundColor: '#161a1d', boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)' }}>
      <style>{`
        @keyframes blink {
          0% { opacity: 0.2; }
          20% { opacity: 1; }
          100% { opacity: 0.2; }
        }
        .typing-dot {
          display: inline-block;
          width: 8px;
          height: 8px;
          margin: 0 2px;
          background: #ced4da;
          border-radius: 50%;
          animation: blink 1.4s infinite both;
        }
        .typing-dot:nth-child(2) { animation-delay: 0.2s; }
        .typing-dot:nth-child(3) { animation-delay: 0.4s; }
        /* Custom scrollbar styles for chat panel */
        .chat-scroll-area::-webkit-scrollbar {
          width: 8px;
        }
        .chat-scroll-area::-webkit-scrollbar-thumb {
          background: #495057;
          border-radius: 8px;
        }
        .chat-scroll-area::-webkit-scrollbar-track {
          background: #23272b;
          border-radius: 8px;
        }
        .chat-scroll-area {
          scrollbar-width: thin;
          scrollbar-color: #495057 #23272b;
        }
      `}</style>
      <div className="flex-1 overflow-y-auto space-y-6 pb-4 chat-scroll-area">
        {messages.map((msg, i) => (
          <div key={i} className={`flex items-start ${msg.sender === 'user' ? 'flex-row-reverse space-x-reverse' : ''} space-x-3`}>
            <div className={`p-2 rounded-full ${msg.sender === 'user' ? 'bg-gray-700/60' : ''}`} style={msg.sender !== 'user' ? { backgroundColor: '#ced4da' } : {}}>
              {msg.sender === 'user' ? <User size={18} className="text-gray-300" /> : <Bot size={18} style={{ color: '#161a1d' }} />}
            </div>
            <div className={`p-4 rounded-2xl ${msg.sender === 'user' ? 'rounded-tr-none' : 'rounded-tl-none'} shadow-lg max-w-lg`} style={msg.sender === 'user' ? { backgroundColor: '#ced4da', color: '#161a1d', border: '1px solid #adb5bd' } : { backgroundColor: 'rgba(255,255,255,0.12)', color: '#f8f9fa', border: '1px solid #343a40' }}>
              {msg.sender === 'user'
                ? msg.text
                : <ReactMarkdown>{msg.text}</ReactMarkdown>
              }
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex items-start space-x-3">
            <div className="p-2 rounded-full" style={{ backgroundColor: '#ced4da' }}>
              <Bot size={18} style={{ color: '#161a1d' }} />
            </div>
            <div className="p-4 rounded-2xl rounded-tl-none shadow-lg max-w-lg" style={{ backgroundColor: 'rgba(255,255,255,0.12)', color: '#f8f9fa', border: '1px solid #343a40' }}>
              <span className="typing-dot"></span>
              <span className="typing-dot"></span>
              <span className="typing-dot"></span>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>
      {suggestedQueries && suggestedQueries.length > 0 && (
        <div className="mb-2 flex space-x-2">
          {suggestedQueries.map((s, i) => (
            <button
              key={i}
              className="flex items-center text-xs p-2 rounded-lg transition-colors duration-200 hover:bg-gray-200"
              style={{ backgroundColor: '#ced4da', color: '#161a1d' }}
              onClick={() => handleSuggestionClick(s)}
            >
              <Lightbulb size={14} className="mr-2" style={{ color: '#161a1d' }} />
              {s}
            </button>
          ))}
        </div>
      )}
      <form className="flex items-center p-3 rounded-lg border border-white/20 mt-3 transition-colors duration-200 focus-within:border-gray-400 focus-within:shadow-md" style={{ backgroundColor: 'rgba(255,255,255,0.07)' }} onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Ask a question..."
          className="flex-1 bg-transparent focus:outline-none p-2 text-gray-100 placeholder-gray-400"
          value={input}
          onChange={e => setInput(e.target.value)}
        />
        <button 
          type="submit" 
          className="p-2 rounded-md transition-colors duration-200 hover:bg-gray-200 disabled:opacity-50 disabled:cursor-not-allowed" 
          style={{ backgroundColor: '#ced4da', color: '#161a1d' }}
          disabled={!input.trim()}
        >
          <Send size={18} />
        </button>
      </form>
    </section>
  );
};

export default ChatPanel; 