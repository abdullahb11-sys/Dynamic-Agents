import React, { useState } from 'react';
import { FileScan, Milestone } from 'lucide-react';

const BACKEND_URL = "http://localhost:8000";

const RightPanel = ({ metadata = {}, queryTrace = [] }) => {
  const [modalOpen, setModalOpen] = useState(false);

  // Close modal on Escape key
  React.useEffect(() => {
    if (!modalOpen) return;
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') setModalOpen(false);
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [modalOpen]);

  return (
    <aside className="h-full w-full border border-neutral-700 shadow-2xl rounded-2xl flex flex-col p-6 min-w-[260px] max-w-xs text-gray-100 overflow-y-auto backdrop-blur-sm" style={{ backgroundColor: '#343a40', boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)' }}>
              <div className="mb-8">
          <h2 className="text-xs font-bold text-gray-300 mb-3 tracking-widest uppercase">Metadata</h2>
          <div className="text-sm space-y-3 p-3 bg-white/10 rounded-lg border border-white/10 shadow-sm">
          <div className="flex justify-between items-center"><span className="font-medium text-gray-400">Source</span><span className="font-semibold text-gray-100">{metadata.source || metadata.Source || '—'}</span></div>
          <div className="flex justify-between items-center"><span className="font-medium text-gray-400">Page</span><span className="font-semibold text-gray-100">{metadata.page || metadata.Page || '—'}</span></div>
          <div className="flex justify-between items-center"><span className="font-medium text-gray-400">Confidence</span><span className="font-semibold text-teal-300">{
            typeof metadata.confidence === 'number' && metadata.confidence > 0
              ? `${(metadata.confidence * 100).toFixed(1)}%`
              : 'N/A'
          }</span></div>
        </div>
      </div>
      <div className="mb-8">
        <h2 className="text-xs font-bold text-gray-300 mb-3 tracking-widest uppercase">Source Preview</h2>
        {metadata.image_path ? (
          <div className="p-3 rounded-lg bg-white/10 h-40 flex items-center justify-center border border-white/10 cursor-pointer shadow-sm hover:shadow-md transition-shadow duration-200" onClick={() => setModalOpen(true)}>
            <img
              src={`${BACKEND_URL}/uploaded_docs/${metadata.image_path}`}
              alt={`Preview of ${metadata.source} page ${metadata.page}`}
              style={{ maxHeight: '100%', maxWidth: '100%', borderRadius: '0.5rem' }}
              onError={e => { e.target.style.display = 'none'; }}
            />
          </div>
        ) : (
          <div className="p-3 rounded-lg bg-white/10 h-40 flex items-center justify-center border border-white/10 shadow-sm">
            <FileScan size={40} className="text-gray-400" />
          </div>
        )}
        {/* Modal for enlarged preview */}
        {modalOpen && (
          <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-70"
            onClick={() => setModalOpen(false)}
            style={{ cursor: 'zoom-out' }}
          >
            <img
              src={`${BACKEND_URL}/uploaded_docs/${metadata.image_path}`}
              alt={`Large preview of ${metadata.source} page ${metadata.page}`}
              style={{ maxHeight: '90vh', maxWidth: '90vw', borderRadius: '1rem', boxShadow: '0 0 32px #000' }}
              onClick={e => e.stopPropagation()}
            />
          </div>
        )}
      </div>
      <div>
        <h2 className="text-xs font-bold text-gray-300 mb-3 tracking-widest uppercase">Query Trace</h2>
        <div className="space-y-4 text-sm bg-white/10 rounded-lg border border-white/10 p-3 shadow-sm">
          {queryTrace && queryTrace.length > 0 ? (
            queryTrace.map((step, idx) => (
              <div key={idx} className="flex items-center">
                <div className="p-2 rounded-full mr-3" style={{ backgroundColor: '#ced4da' }}><Milestone size={16} style={{ color: '#161a1d' }} /></div>
                <span className="font-medium text-gray-100">{step}</span>
              </div>
            ))
          ) : (
            <div className="flex items-center"><div className="p-2 rounded-full mr-3" style={{ backgroundColor: '#ced4da' }}><Milestone size={16} style={{ color: '#161a1d' }} /></div><span className="font-medium text-gray-100">No trace available</span></div>
          )}
        </div>
      </div>
    </aside>
  );
};

export default RightPanel; 