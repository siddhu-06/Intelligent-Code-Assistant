function formatScore(score) {
  if (typeof score !== 'number') {
    return '0.000';
  }
  return score.toFixed(3);
}


export default function ResultPanel({ result, loading }) {
  if (loading) {
    return (
      <aside className="panel result-panel">
        <div className="empty-state">Running classifier, graph route, retrieval, and Gemini analysis...</div>
      </aside>
    );
  }

  if (!result) {
    return (
      <aside className="panel result-panel">
        <div className="empty-state">Analysis results will appear here.</div>
      </aside>
    );
  }

  const isHighRisk = result.risk_level === 'HIGH';

  return (
    <aside className="panel result-panel">
      <div className="metrics">
        <div>
          <span className="metric-label">Risk score</span>
          <strong>{formatScore(result.risk_score)}</strong>
        </div>
        <div>
          <span className="metric-label">Risk level</span>
          <strong className={isHighRisk ? 'risk-high' : 'risk-low'}>{result.risk_level}</strong>
        </div>
        <div>
          <span className="metric-label">Path taken</span>
          <strong>{result.path_taken}</strong>
        </div>
      </div>

      {isHighRisk && (
        <section className="rag-section">
          <h2>Retrieved RAG knowledge</h2>
          {result.retrieved_docs?.length ? (
            <div className="rag-list">
              {result.retrieved_docs.map((doc, index) => (
                <article className="rag-item" key={`${doc.pattern}-${index}`}>
                  <div className="rag-title">{doc.pattern}</div>
                  <p>{doc.bug}</p>
                  <p><strong>Fix:</strong> {doc.fix}</p>
                </article>
              ))}
            </div>
          ) : (
            <p className="muted">No RAG documents were returned.</p>
          )}
        </section>
      )}

      <section className="analysis-section">
        <h2>Final analysis</h2>
        <pre>{result.analysis}</pre>
      </section>
    </aside>
  );
}
