import { useState, useRef } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = 'http://127.0.0.1:8000';

function App() {
  const [files, setFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [uploadedDocs, setUploadedDocs] = useState([]);
  const [question, setQuestion] = useState('');
  const [asking, setAsking] = useState(false);
  const [conversation, setConversation] = useState([]);
  const fileInputRef = useRef(null);

  const handleFileSelect = (e) => {
    setFiles(Array.from(e.target.files));
  };

  const handleUpload = async () => {
    if (files.length === 0) return;
    setUploading(true);

    const formData = new FormData();
    files.forEach((file) => formData.append('files', file));

    try {
      const res = await axios.post(`${API_URL}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      const successFiles = res.data.results
        .filter((r) => r.status === 'success')
        .map((r) => r.filename);

      setUploadedDocs((prev) => [...new Set([...prev, ...successFiles])]);
      setFiles([]);
      if (fileInputRef.current) fileInputRef.current.value = '';
    } catch (err) {
      alert('Upload failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setUploading(false);
    }
  };

  const handleAsk = async () => {
    if (!question.trim()) return;
    setAsking(true);
    const currentQuestion = question;
    setQuestion('');

    try {
      const res = await axios.post(`${API_URL}/query`, {
        question: currentQuestion,
      });

      setConversation((prev) => [
        ...prev,
        {
          question: currentQuestion,
          answer: res.data.answer,
          sources: res.data.sources,
        },
      ]);
    } catch (err) {
      setConversation((prev) => [
        ...prev,
        {
          question: currentQuestion,
          answer: 'Error: ' + (err.response?.data?.detail || err.message),
          sources: [],
        },
      ]);
    } finally {
      setAsking(false);
    }
  };

  return (
    <div className="app">
      <header className="masthead">
        <span className="eyebrow">Vol. 01 — GenAI Knowledge Base</span>
        <h1>The Reading Room</h1>
        <p className="tagline">Upload documents to the shelf, then ask the desk.</p>
      </header>

      <div className="layout">
        {/* LEFT PANEL — THE SHELF */}
        <aside className="shelf">
          <h2 className="panel-title">The Shelf</h2>

          <div className="upload-box">
            <input
              type="file"
              accept=".pdf"
              multiple
              ref={fileInputRef}
              onChange={handleFileSelect}
              id="file-input"
              className="file-input-hidden"
            />
            <label htmlFor="file-input" className="file-label">
              {files.length > 0
                ? `${files.length} file(s) selected`
                : '+ Choose PDF documents'}
            </label>

            <button
              className="upload-btn"
              onClick={handleUpload}
              disabled={files.length === 0 || uploading}
            >
              {uploading ? 'Filing away…' : 'Add to shelf'}
            </button>
          </div>

          <div className="doc-list">
            {uploadedDocs.length === 0 ? (
              <p className="empty-note">No documents shelved yet.</p>
            ) : (
              uploadedDocs.map((doc, i) => (
                <div className="doc-card" key={i}>
                  <span className="doc-index">{String(i + 1).padStart(2, '0')}</span>
                  <span className="doc-name">{doc}</span>
                </div>
              ))
            )}
          </div>
        </aside>

        {/* RIGHT PANEL — THE DESK */}
        <main className="desk">
          <h2 className="panel-title">The Desk</h2>

          <div className="conversation">
            {conversation.length === 0 ? (
              <p className="empty-note">
                Ask something about the documents on the shelf.
              </p>
            ) : (
              conversation.map((turn, i) => (
                <div className="turn" key={i}>
                  <p className="q-text">{turn.question}</p>
                  <div className="answer-block">
                    <p className="a-text">{turn.answer}</p>

                    {turn.sources && turn.sources.length > 0 && (
                      <div className="sources">
                        <span className="sources-label">Consulted</span>
                        <div className="source-cards">
                          {[...new Set(turn.sources.map((s) => s.source))].map(
                            (src, j) => (
                              <span className="source-tag" key={j}>
                                {src}
                              </span>
                            )
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
            {asking && <p className="thinking">Consulting the shelf…</p>}
          </div>

          <div className="ask-bar">
            <input
              type="text"
              placeholder="Ask a question about your documents…"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleAsk()}
              disabled={asking}
            />
            <button onClick={handleAsk} disabled={asking || !question.trim()}>
              Ask
            </button>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;