// src/services/api.js
import axios from 'axios';

// Use Vite env variable with fallback to localhost:8000
const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const getHealth = () => axios.get(`${BASE_URL}/health`);
export const getModelInfo = () => axios.get(`${BASE_URL}/model-info`);
export const scoreTransaction = (payload) =>
  axios.post(`${BASE_URL}/score`, payload, { timeout: 5000 });
