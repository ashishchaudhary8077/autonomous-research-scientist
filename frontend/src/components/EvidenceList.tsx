import React from 'react';

interface Evidence {
  evidence_id: string;
  source_title: string;
  claim: string;
  url: string;
}

export const EvidenceList: React.FC<{ evidence: Evidence[] }> = ({ evidence }) => {
  return (
    <div className="space-y-4">
      {evidence.map((item) => (
        <div key={item.evidence_id} className="p-4 bg-gray-900 border border-gray-800 rounded">
          <h3 className="font-bold text-white">{item.source_title}</h3>
          <p className="text-sm text-gray-300 mt-1">{item.claim}</p>
          <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-xs text-blue-400 mt-2 block underline">
            View Source
          </a>
        </div>
      ))}
    </div>
  );
};
