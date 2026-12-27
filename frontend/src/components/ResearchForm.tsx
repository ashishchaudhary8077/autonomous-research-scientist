import React, { useState } from 'react';
import { startResearch } from '../services/api';

interface Props {
  onStart: (sessionId: string) => void;
}

export const ResearchForm: React.FC<Props> = ({ onStart }) => {
  const [question, setQuestion] = useState('');
  const [profile, setProfile] = useState('standard');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await startResearch(question, profile);
      onStart(data.session_id);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto mt-20 p-10 bg-background-900 border border-gray-800 rounded-lg shadow-2xl">
      <h2 className="text-3xl font-light text-white mb-8">Initialize <span className="text-accent-primary">Research</span></h2>
      <form onSubmit={handleSubmit}>
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          rows={4}
          className="w-full p-4 mb-4 bg-background-950 text-white rounded border border-gray-800 focus:border-accent-primary outline-none transition"
          placeholder="Enter research command..."
        />
        <div className="mb-6">
          <label className="block text-xs uppercase tracking-wider text-gray-400 mb-2">Research Depth Profile</label>
          <select
            value={profile}
            onChange={(e) => setProfile(e.target.value)}
            className="w-full p-3 bg-background-950 text-white rounded border border-gray-800 focus:border-accent-primary outline-none transition"
          >
            <option value="quick">Quick (Fastest, concise report)</option>
            <option value="standard">Standard (Balanced, comprehensive multi-section report)</option>
            <option value="deep">Deep (Exhaustive analysis, maximum source coverage)</option>
          </select>
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full px-6 py-4 bg-accent-primary text-white font-bold rounded hover:bg-blue-700 disabled:bg-gray-800 transition"
        >
          {loading ? 'Initializing Autonomous Loop...' : 'Execute Research'}
        </button>
      </form>
    </div>
  );
};
