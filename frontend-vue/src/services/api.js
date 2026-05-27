import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export async function sendChatQuestion(question) {
  const response = await axios.post(`${API_BASE}/api/chat`, { question });
  return response.data;
}

export async function fetchMetadata() {
  const response = await axios.get(`${API_BASE}/api/metadata`);
  return response.data;
}

export async function healthCheck() {
  const response = await axios.get(`${API_BASE}/api/health`);
  return response.data;
}
