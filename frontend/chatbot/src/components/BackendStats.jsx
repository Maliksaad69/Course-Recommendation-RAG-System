import React, { useState } from 'react';
import { Database, Server, RefreshCw, Cpu, Layers, CheckCircle2, ShieldCheck } from 'lucide-react';

const BackendStats = ({ stats, refreshStats }) => {
  const [ingesting, setIngesting] = useState(false);
  const [ingestMsg, setIngestMsg] = useState('');

  const triggerIngest = () => {
    setIngesting(true);
    setIngestMsg('Triggering ingestion pipeline in background...');

    fetch('http://localhost:8000/ingest', { method: 'POST' })
      .then((res) => res.json())
      .then((data) => {
        setIngestMsg(data.message || 'Ingestion started!');
        setIngesting(false);
        setTimeout(() => refreshStats(), 3000);
      })
      .catch((err) => {
        setIngestMsg('Error triggering ingestion: ' + err.message);
        setIngesting(false);
      });
  };

  return (
    <div className="stats-container">
      <div className="stats-header glass-panel">
        <div>
          <span className="stats-badge">RAG SYSTEM METRICS</span>
          <h2 className="stats-title">Vector Database & Backend Health</h2>
          <p className="stats-subtitle">
            Monitor the status of Qdrant vector database storage, LLM providers (Mistral / Groq), and indexed datasets.
          </p>
        </div>
      </div>

      {/* Metrics Cards */}
      <div className="metrics-grid">
        <div className="metric-card glass-panel">
          <div className="metric-icon-wrapper green">
            <Server size={24} />
          </div>
          <div>
            <span className="metric-label">API Server</span>
            <h3 className="metric-value">{stats?.status === 'online' ? 'Online (8000)' : 'Offline'}</h3>
            <span className="metric-sub">FastAPI Async Server</span>
          </div>
        </div>

        <div className="metric-card glass-panel">
          <div className="metric-icon-wrapper cyan">
            <Database size={24} />
          </div>
          <div>
            <span className="metric-label">Qdrant Vector DB</span>
            <h3 className="metric-value">{stats?.qdrant_url || 'http://localhost:6333'}</h3>
            <span className="metric-sub">Cosine Similarity Index</span>
          </div>
        </div>

        <div className="metric-card glass-panel">
          <div className="metric-icon-wrapper purple">
            <Layers size={24} />
          </div>
          <div>
            <span className="metric-label">Indexed Catalog</span>
            <h3 className="metric-value">{stats?.total_courses || 0} Courses</h3>
            <span className="metric-sub">{stats?.total_reviews || 0} Matched Reviews</span>
          </div>
        </div>

        <div className="metric-card glass-panel">
          <div className="metric-icon-wrapper orange">
            <Cpu size={24} />
          </div>
          <div>
            <span className="metric-label">LLM Providers</span>
            <div className="provider-badges">
              <span className={`p-tag ${stats?.mistral_available ? 'active' : ''}`}>
                Mistral {stats?.mistral_available ? '✓' : '✗'}
              </span>
              <span className={`p-tag ${stats?.groq_available ? 'active' : ''}`}>
                Groq {stats?.groq_available ? '✓' : '✗'}
              </span>
            </div>
            <span className="metric-sub">FastEmbed BAAI/bge-small-en</span>
          </div>
        </div>
      </div>

      {/* Ingestion Pipeline Box */}
      <div className="ingest-box glass-panel">
        <div className="ingest-info">
          <h3>Re-ingest Data Pipeline</h3>
          <p>
            Re-matches student course reviews against the syllabus catalog, generates semantic text chunks, embeds using BAAI/bge-small-en-v1.5, and updates Qdrant vector collection.
          </p>
        </div>

        <button
          className="ingest-btn"
          onClick={triggerIngest}
          disabled={ingesting}
        >
          <RefreshCw size={18} className={ingesting ? 'spinning' : ''} />
          <span>{ingesting ? 'Ingesting Data...' : 'Trigger Re-Ingestion'}</span>
        </button>

        {ingestMsg && <p className="ingest-msg">{ingestMsg}</p>}
      </div>
    </div>
  );
};

export default BackendStats;
