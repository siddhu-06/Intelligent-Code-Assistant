import axios from 'axios';


const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 60000,
});


export async function analyzeCode(code) {
  try {
    const response = await api.post('/analyze', { code });
    return response.data;
  } catch (error) {
    if (!error.response) {
      throw new Error('Backend connection failed. Start FastAPI with: uvicorn main:app --reload');
    }

    const detail = error.response.data?.detail || 'Analysis failed on the backend.';
    throw new Error(detail);
  }
}
