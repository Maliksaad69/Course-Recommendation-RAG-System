import React from 'react';
import { Sparkles, Database, Cpu, BookOpen, MessageSquare, Activity, ChevronDown } from 'lucide-react';

const Navbar = ({ activeTab, setActiveTab, stats, selectedProvider, setSelectedProvider }) => {
  return (
    <header className="navbar-header">
      <div className="navbar-container">
        {/* Brand Logo & Title */}
        <div className="navbar-brand">
          <div className="logo-wrapper">
            <img src="/nastp_logo.png" alt="NASTP Logo" className="nastp-logo" />
          </div>
          <div className="brand-text">
            <div className="brand-badge">
              <span className="badge-dot"></span>
              <span>NASTP ACADEMIC RAG</span>
            </div>
            <h1 className="brand-title">Course Advisor AI</h1>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="navbar-nav">
          <button
            onClick={() => setActiveTab('chat')}
            className={`nav-link ${activeTab === 'chat' ? 'active' : ''}`}
          >
            <MessageSquare size={18} />
            <span>AI Advisor</span>
          </button>

          <button
            onClick={() => setActiveTab('catalog')}
            className={`nav-link ${activeTab === 'catalog' ? 'active' : ''}`}
          >
            <BookOpen size={18} />
            <span>Course Catalog</span>
            {stats?.total_courses ? (
              <span className="count-pill">{stats.total_courses}</span>
            ) : null}
          </button>

          <button
            onClick={() => setActiveTab('stats')}
            className={`nav-link ${activeTab === 'stats' ? 'active' : ''}`}
          >
            <Activity size={18} />
            <span>System Health</span>
          </button>
        </nav>

        {/* Status & Model Selection */}
        <div className="navbar-actions">
          {/* Provider Selector dropdown */}
          <div className="provider-selector">
            <Cpu size={15} className="provider-icon" />
            <select
              value={selectedProvider}
              onChange={(e) => setSelectedProvider(e.target.value)}
              className="provider-select"
            >
              <option value="auto">Auto LLM</option>
              <option value="mistral">Mistral AI</option>
              <option value="groq">Groq Llama 3</option>
            </select>
          </div>

          {/* Backend Status indicator */}
          <div className={`status-pill ${stats?.status === 'online' ? 'online' : 'offline'}`}>
            <span className="status-dot"></span>
            <span>{stats?.status === 'online' ? 'Backend Ready' : 'Connecting...'}</span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Navbar;
