# Intelligent Code Assistant

An AI-powered Python code analysis app that combines a React frontend, FastAPI backend, Scikit-learn risk classifier, FAISS retrieval, LangChain prompts, LangGraph routing, and Google Gemini generation.

Users paste Python code, click **Analyze Code**, and receive:

- Bug risk score
- Risk level: `HIGH` or `LOW`
- Path taken: `RAG + Gemini` or `Direct Gemini`
- Retrieved RAG knowledge for high-risk code
- Gemini-generated bug explanation, fixed code, and safer implementation notes

## Architecture

```text
React UI
  -> FastAPI /analyze
  -> LangGraph StateGraph
  -> Scikit-learn risk classifier
      -> HIGH risk: FAISS retrieval -> RAG prompt -> Gemini
      -> LOW risk: Direct prompt -> Gemini
  -> JSON response rendered in React
```

This is an agentic workflow rather than a hardcoded response system. LangGraph controls the route through separate nodes for classification, retrieval, prompt building, and generation.

## Tech Stack

- **Frontend:** React, Vite, Axios
- **Backend:** FastAPI, Pydantic, Uvicorn
- **ML:** Scikit-learn, Logistic Regression, TF-IDF character n-grams
- **RAG:** FAISS, HuggingFaceEmbeddings, `sentence-transformers/all-MiniLM-L6-v2`
- **Agent workflow:** LangGraph `StateGraph`
- **LLM layer:** LangChain + Google Gemini API

## Project Structure

```text
code-assistant/
├── backend/
│   ├── main.py
│   ├── graph/
│   │   ├── state.py
│   │   ├── nodes.py
│   │   └── pipeline.py
│   ├── ml/
│   │   ├── train.py
│   │   ├── predict.py
│   │   └── model.pkl
│   ├── rag/
│   │   ├── build_index.py
│   │   ├── retrieve.py
│   │   └── faiss_index/
│   ├── data/
│   │   └── bug_examples.json
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── components/
│   │       ├── CodeEditor.jsx
│   │       └── ResultPanel.jsx
│   └── package.json
├── requirements.txt
└── README.md
```

## Setup

### 1. Backend

```bat
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r ../requirements.txt
copy .env.example .env
python ml/train.py
python rag/build_index.py
uvicorn main:app --reload
```

PowerShell alternative for creating `.env`:

```powershell
Copy-Item .env.example .env
```

### 2. Gemini API Key

Create a Gemini API key from Google AI Studio:

```text
https://aistudio.google.com/app/apikey
```

Then edit `backend/.env`:

```env
GOOGLE_API_KEY=your_real_key_here
COMPLEX_GEMINI_MODEL=gemini-2.5-flash
MEDIUM_GEMINI_MODEL=gemini-2.5-flash-lite
SMALL_GEMINI_MODEL=gemini-2.5-flash-lite
```

The app uses Gemini Flash for complex or high-risk code and Flash Lite for smaller or lower-risk analysis. If a configured model is unavailable, the backend retries with the supported fallback models.

### 3. Frontend

```bat
cd frontend
npm install
npm start
```

Open:

```text
http://localhost:3000
```

Backend API:

```text
http://localhost:8000
```

## API

### Health Check

```http
GET /health
```

Response:

```json
{
  "status": "ok"
}
```

### Analyze Code

```http
POST /analyze
```

Request:

```json
{
  "code": "def process(data):\n    for i in range(len(data)):\n        result = eval(data[i])"
}
```

Response:

```json
{
  "risk_score": 0.604,
  "risk_level": "HIGH",
  "path_taken": "RAG + Gemini",
  "analysis": "Gemini-generated analysis...",
  "retrieved_docs": []
}
```

## Demo Test Cases

### Buggy Example

```python
def process(data):
    for i in range(len(data)):
        result = eval(data[i])
```

Expected behavior:

- Risk level: `HIGH`
- Path: `RAG + Gemini`
- Retrieves relevant knowledge such as `range(len())` and `eval()`

### Clean Example

```python
def process(data):
    for item in data:
        try:
            result = int(item)
        except ValueError as e:
            print(f"Skipping invalid item: {e}")
```

Expected behavior:

- Risk level: `LOW`
- Path: `Direct Gemini`
- No RAG documents returned

## How It Works

1. **Classify:** Scikit-learn Logistic Regression predicts a bug-risk score from TF-IDF character n-gram features.
2. **Route:** LangGraph checks the risk score.
3. **Retrieve:** High-risk code triggers FAISS similarity search over bug-pattern knowledge.
4. **Prompt:** LangChain prompt templates build either a direct prompt or RAG-augmented prompt.
5. **Generate:** Google Gemini returns bugs found, fixed code, explanation, and why the fix is safer.

## Resume Summary

**Intelligent Code Assistant | React.js, FastAPI, LangChain, LangGraph, FAISS, Scikit-learn, Google Gemini API**

- Built an AI-powered code analysis tool that reviews user-submitted Python code, flags potential bug risks, and returns optimized fixes with clear explanations.
- Trained a Logistic Regression classifier with TF-IDF character n-grams to detect bug-prone patterns and assign risk scores.
- Routed high-risk code through a FAISS-based RAG pipeline that retrieves relevant bug-pattern knowledge before Gemini generation.
- Orchestrated the prediction -> retrieval -> generation workflow using LangGraph and LangChain, keeping each stage modular and easy to extend.
- Delivered the system through a FastAPI backend and React frontend where users paste code, click Analyze, and receive human-readable feedback generated by Google Gemini API.

## Troubleshooting

- If the ML model is missing, run `python ml/train.py` from `backend`.
- If the FAISS index is missing, run `python rag/build_index.py` from `backend`.
- If Gemini fails, confirm `backend/.env` contains a valid `GOOGLE_API_KEY`.
- If the frontend cannot connect, make sure FastAPI is running at `http://localhost:8000`.
