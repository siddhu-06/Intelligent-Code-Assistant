import { useState } from 'react';

import { analyzeCode } from './api';
import CodeEditor from './components/CodeEditor.jsx';
import ResultPanel from './components/ResultPanel.jsx';


const DEFAULT_CODE = `def process(data):
    for i in range(len(data)):
        result = eval(data[i])
        print(result)`;


export default function App() {
  const [code, setCode] = useState(DEFAULT_CODE);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleAnalyze() {
    if (!code.trim() || loading) {
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const data = await analyzeCode(code);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">ML + RAG + LangGraph + Gemini</p>
          <h1>Intelligent Code Assistant</h1>
        </div>
      </header>

      <section className="workspace">
        <div className="panel editor-panel">
          <CodeEditor value={code} onChange={setCode} />
          <div className="actions">
            <button className="analyze-button" onClick={handleAnalyze} disabled={loading || !code.trim()}>
              {loading ? 'Analyzing...' : 'Analyze Code'}
            </button>
          </div>
          {error && <div className="error-message">{error}</div>}
        </div>

        <ResultPanel result={result} loading={loading} />
      </section>
    </main>
  );
}
