import axios from 'axios';

const API_BASE = '/api/v1';

export const startResearch = async (question: string, profile: string = 'standard') => {
  const response = await axios.post(`${API_BASE}/research/start`, { question, profile });
  return response.data;
};

export const getResearchStatus = async (sessionId: string) => {
  const response = await axios.get(`${API_BASE}/research/${sessionId}/status`);
  return response.data;
};

export const getDetails = async (sessionId: string) => {
  const response = await axios.get(`${API_BASE}/research/${sessionId}/details`);
  return response.data;
};

export const getEvidence = async (sessionId: string) => {
  const response = await axios.get(`${API_BASE}/research/${sessionId}/evidence`);
  return response.data;
};
