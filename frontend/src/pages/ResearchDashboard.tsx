import React, { useState, useEffect } from 'react';
import { ResearchForm } from '../components/ResearchForm';
import { getResearchStatus, getDetails, getEvidence } from '../services/api';
import { EvidenceList } from '../components/EvidenceList';

const ResearchDashboard: React.FC = () => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [status, setStatus] = useState<string>('idle');
  const [data, setData] = useState<any>(null);
  const [evidence, setEvidence] = useState<any[]>([]);

  useEffect(() => {
    if (sessionId) {
      const interval = setInterval(async () => {
        try {
            const [statusRes, detailsRes, evidenceRes] = await Promise.all([
              getResearchStatus(sessionId),
              getDetails(sessionId),
              getEvidence(sessionId)
            ]);
            setStatus(statusRes.status);
            setData(detailsRes);
            setEvidence(evidenceRes.evidence || []);

            if (statusRes.status === 'COMPLETED' || statusRes.status === 'FAILED') {
               clearInterval(interval);
            }
        } catch (e) { console.error("Polling error:", e); }
      }, 2000);
      return () => clearInterval(interval);
    }
  }, [sessionId]);

  if (!sessionId) return <ResearchForm onStart={setSessionId} />;

  return (
    <div className="grid grid-cols-12 gap-6">
      <div className="col-span-12 flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">Research Workspace</h2>
        <button
          onClick={() => setSessionId(null)}
          className="px-4 py-2 bg-gray-800 text-gray-300 rounded hover:bg-gray-700"
        >
          New Research
        </button>
      </div>

      {/* Main Workspace */}
      <div className="col-span-8 space-y-6">
        <div className="p-8 bg-background-900 border border-gray-800 rounded-lg shadow-2xl">
          <h2 className="text-sm uppercase tracking-widest text-accent-primary mb-2">Research Question</h2>
          <p className="text-3xl font-light text-white leading-tight">{data?.question}</p>
        </div>

        <div className="p-8 bg-background-900 border border-gray-800 rounded-lg">
           <h3 className="text-lg font-bold text-white mb-4">Autonomous Research Timeline</h3>
           <div className="space-y-4">
              {data?.progress_log?.length > 0 ? (
                  data.progress_log.map((log: string, i: number) => (
                    <p key={i} className="text-sm font-mono text-gray-400 border-l-2 border-accent-secondary pl-4 py-1">
                        {log}
                    </p>
                  ))
              ) : (
                  <p className="text-gray-600 italic">Initializing autonomous orchestration...</p>
              )}
           </div>
        </div>

        {status === 'FAILED' && (
            <div className="p-8 bg-red-900/20 border border-red-500 rounded-lg">
                <h3 className="text-lg font-bold text-red-500 mb-4">Research Process Failed</h3>
                <p className="text-gray-300">The research process has encountered an error and could not be completed.</p>
                {data?.progress_log?.length > 0 && (
                  <p className="text-sm text-gray-400 mt-2">Latest log: {data.progress_log[data.progress_log.length - 1]}</p>
                )}
            </div>
        )}

        {status === 'COMPLETED' && data?.final_report && (
            <div className="p-8 bg-background-900 border border-accent-primary rounded-lg">
                <div className="flex justify-between items-center mb-4">
                    <h3 className="text-lg font-bold text-white">Final Research Report</h3>
                    <div className="flex space-x-2">
                        <button
                            onClick={() => navigator.clipboard.writeText(data.final_report)}
                            className="px-3 py-1 bg-accent-primary text-gray-900 rounded text-xs font-bold hover:bg-accent-secondary"
                        >
                            Copy Report
                        </button>
                        <a
                            href={`/api/v1/research/${sessionId}/report.md`}
                            download={`research_report_${sessionId}.md`}
                            className="px-3 py-1 bg-gray-800 text-gray-300 rounded text-xs font-bold hover:bg-gray-700"
                        >
                            Download Markdown
                        </a>
                        <a
                            href={`/api/v1/research/${sessionId}/report.pdf`}
                            download={`research_report_${sessionId}.pdf`}
                            className="px-3 py-1 bg-gray-800 text-gray-300 rounded text-xs font-bold hover:bg-gray-700"
                        >
                            Download PDF
                        </a>
                    </div>
                </div>
                <div className="prose prose-invert max-w-none text-gray-300 whitespace-pre-line leading-relaxed">
                    {data.final_report}
                </div>
            </div>
        )}
      </div>

      {/* Sidebar Metrics */}
      <div className="col-span-4 space-y-6">
        <div className="p-6 bg-background-800 border border-gray-700 rounded-lg">
            <h3 className="text-sm text-gray-400 uppercase tracking-wider mb-4">Live Operational Metrics</h3>
            <div className="grid grid-cols-2 gap-4">
                <div className="p-4 bg-background-950 rounded border border-gray-800">
                    <div className="text-xs text-gray-500">Iterations</div>
                    <div className="text-xl font-mono text-white">{data?.metrics?.iterations || 0}</div>
                </div>
                 <div className="p-4 bg-background-950 rounded border border-gray-800">
                    <div className="text-xs text-gray-500">API Calls</div>
                    <div className="text-xl font-mono text-white">{data?.metrics?.api_calls || 0}</div>
                </div>
            </div>
            <div className="mt-4 p-4 bg-background-950 rounded border border-gray-800">
                <div className="text-xs text-gray-500">Research State</div>
                <div className="text-xl font-mono text-accent-primary">{status}</div>
            </div>
        </div>

        <div className="p-6 bg-background-800 border border-gray-700 rounded-lg">
            <h3 className="text-sm text-gray-400 uppercase tracking-wider mb-4">Collected Evidence ({evidence.length})</h3>
             {evidence.length > 0 ? (
                 <div className="space-y-3">
                    {evidence.map((item, i) => (
                        <div key={i} className="text-sm bg-background-950 p-4 rounded border border-gray-800">
                            <div className="flex justify-between items-center mb-1">
                                <span className="px-2 py-0.5 bg-accent-primary/20 text-accent-primary font-mono text-xs rounded font-bold">
                                    [{item.source_id || `S${item.source_index || i+1}`}]
                                </span>
                                <span className="text-xs text-gray-500 font-mono truncate max-w-[150px]">
                                    {item.source_domain || 'web'}
                                </span>
                            </div>
                            <div className="font-bold text-white text-xs mb-1">{item.source_title}</div>
                            <div className="text-gray-400 text-xs mb-2">"{item.claim || item.snippet}"</div>
                            <div className="flex justify-between items-center text-xs">
                                <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-accent-primary underline hover:text-accent-secondary">
                                    View Source
                                </a>
                                {item.publication_date && item.publication_date !== 'Unknown' && (
                                    <span className="text-gray-500">{item.publication_date}</span>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
             ) : (
                 <div className="p-4 bg-yellow-900/20 border border-yellow-600/40 rounded text-yellow-300 text-xs italic">
                     ⚠️ Evidence Unavailable: Retrieval returned zero sources or failed. Report generated with limitation disclosures.
                 </div>
             )}
        </div>
      </div>
    </div>
  );
};

export default ResearchDashboard;
