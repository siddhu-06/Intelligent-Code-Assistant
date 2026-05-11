export default function CodeEditor({ value, onChange }) {
  return (
    <div className="code-editor">
      <label htmlFor="code-input">Python code</label>
      <textarea
        id="code-input"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        spellCheck="false"
        rows={18}
        placeholder="Paste Python code here"
      />
    </div>
  );
}
