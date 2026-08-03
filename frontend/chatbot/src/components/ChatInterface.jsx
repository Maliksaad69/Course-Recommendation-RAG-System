import React, { useState, useRef, useEffect } from 'react';
import { marked } from 'marked';
import { Send, Bot, User, Sparkles, Layers, ChevronDown, ChevronUp, RefreshCw, Trash2, HelpCircle, BookOpen, ExternalLink, Zap } from 'lucide-react';
import CourseDetailModal from './CourseDetailModal';

import { API_BASE_URL } from '../config';

// Configure marked options
marked.setOptions({
  gfm: true,
  breaks: true,
});

const SUGGESTIONS = [
  {
    icon: '⚡',
    title: 'Light Workload & No Final Exam',
    query: 'Which courses have a light workload, easy grading, or no final exam based on student reviews and syllabi?',
  },
  {
    icon: '🤖',
    title: 'AI & Data Science Courses',
    query: 'What courses are available related to Artificial Intelligence, Machine Learning, or Computer Science?',
  },
  {
    icon: '💬',
    title: 'POL246 Course Reviews',
    query: 'What are students saying in their reviews about POL246? Summarize difficulty, grading, and overall feedback.',
  },
  {
    icon: '📚',
    title: 'Prerequisites & Grading Schemes',
    query: 'Compare the grading breakdown and prerequisites for the top 3 courses in the catalog.',
  },
];

const ChatInterface = ({ selectedProvider, setSelectedProvider }) => {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      sender: 'ai',
      text: '### Welcome to NASTP Academic AI Advisor! 🚀\n\nI am your intelligent RAG course recommendation system powered by **Qdrant Vector DB** and **Mistral / Groq LLMs**. \n\nAsk me anything about course syllabi, grading schemes, textbooks, prerequisites, or authentic student reviews!',
      provider: 'System',
      model: 'Qdrant RAG',
      chunks: [],
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [expandedChunksMsgId, setExpandedChunksMsgId] = useState(null);
  const [modalCourseCode, setModalCourseCode] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (textToSend) => {
    const prompt = textToSend || query;
    if (!prompt.trim() || loading) return;

    const userMsgId = Date.now().toString();
    const userMsg = {
      id: userMsgId,
      sender: 'user',
      text: prompt,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setQuery('');
    setLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: prompt,
          limit: 6,
          provider: selectedProvider,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to reach AI backend server');
      }

      const data = await response.json();
      const aiMsg = {
        id: (Date.now() + 1).toString(),
        sender: 'ai',
        text: data.answer,
        provider: data.provider,
        model: data.model,
        chunks: data.retrieved_chunks || [],
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages((prev) => [...prev, aiMsg]);
    } catch (err) {
      console.error(err);
      const errorMsg = {
        id: (Date.now() + 1).toString(),
        sender: 'ai',
        text: `⚠️ **Connection Error**: ${err.message}\n\nPlease verify that the backend server is running at \`http://localhost:8000\`.`,
        provider: 'System',
        model: 'Error',
        chunks: [],
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([
      {
        id: 'welcome',
        sender: 'ai',
        text: '### Welcome to NASTP Academic AI Advisor! 🚀\n\nI am your intelligent RAG course recommendation system. Ask me anything about course syllabi, grading schemes, textbooks, prerequisites, or authentic student reviews!',
        provider: 'System',
        model: 'Qdrant RAG',
        chunks: [],
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      },
    ]);
  };

  return (
    <div className="chat-container">
      {/* Suggestions Banner (only if 1 message) */}
      {messages.length <= 1 && (
        <div className="suggestions-wrapper">
          <div className="suggestions-header">
            <Sparkles size={16} className="sparkle-icon" />
            <span>SUGGESTED QUERIES FOR NASTP COURSES</span>
          </div>
          <div className="suggestions-grid">
            {SUGGESTIONS.map((item, idx) => (
              <div
                key={idx}
                className="suggestion-card glass-panel glass-panel-interactive"
                onClick={() => handleSend(item.query)}
              >
                <span className="suggestion-emoji">{item.icon}</span>
                <h4>{item.title}</h4>
                <p>{item.query}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Messages Scroll Area */}
      <div className="messages-list">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`message-row ${msg.sender === 'user' ? 'user-row' : 'ai-row'}`}
          >
            <div className={`avatar ${msg.sender === 'user' ? 'user-avatar' : 'ai-avatar'}`}>
              {msg.sender === 'user' ? (
                <User size={18} />
              ) : (
                <img src="/nastp_logo.png" alt="NASTP" className="avatar-img" />
              )}
            </div>

            <div className="message-content-wrapper">
              <div className="message-header">
                <span className="sender-name">
                  {msg.sender === 'user' ? 'You' : 'NASTP Advisor AI'}
                </span>
                {msg.provider && (
                  <span className="model-badge">
                    {msg.provider} • {msg.model}
                  </span>
                )}
                <span className="message-time">{msg.timestamp}</span>
              </div>

              <div className={`message-bubble glass-panel ${msg.sender === 'user' ? 'user-bubble' : 'ai-bubble'}`}>
                {msg.sender === 'user' ? (
                  <p>{msg.text}</p>
                ) : (
                  <div
                    className="markdown-body"
                    dangerouslySetInnerHTML={{ __html: marked.parse(msg.text || '') }}
                  />
                )}
              </div>

              {/* Retrieved Chunks / Vector DB Sources Drawer */}
              {msg.chunks && msg.chunks.length > 0 && (
                <div className="chunks-drawer-container">
                  <button
                    className="chunks-toggle-btn"
                    onClick={() =>
                      setExpandedChunksMsgId(expandedChunksMsgId === msg.id ? null : msg.id)
                    }
                  >
                    <Layers size={14} />
                    <span>
                      {expandedChunksMsgId === msg.id ? 'Hide' : 'Inspect'} {msg.chunks.length} Retrieved Qdrant Vector Chunks
                    </span>
                    {expandedChunksMsgId === msg.id ? (
                      <ChevronUp size={14} />
                    ) : (
                      <ChevronDown size={14} />
                    )}
                  </button>

                  {expandedChunksMsgId === msg.id && (
                    <div className="chunks-panel glass-panel">
                      <div className="chunks-panel-header">
                        <span className="chunks-title">Semantic Context Chunks (Vector Search Evidence)</span>
                      </div>
                      <div className="chunks-list">
                        {msg.chunks.map((chunk, cIdx) => {
                          const payload = chunk.payload || {};
                          const score = chunk.score ? (chunk.score * 100).toFixed(1) : null;
                          return (
                            <div key={cIdx} className="chunk-card">
                              <div className="chunk-card-top">
                                <span className={`chunk-type-badge ${payload.type}`}>
                                  {payload.type ? payload.type.toUpperCase() : 'SNIPPET'}
                                </span>
                                {payload.course_code && (
                                  <button
                                    className="chunk-course-link"
                                    onClick={() => setModalCourseCode(payload.course_code)}
                                  >
                                    <span>{payload.course_code}</span>
                                    <ExternalLink size={12} />
                                  </button>
                                )}
                                {score && <span className="score-badge">Score: {score}%</span>}
                              </div>
                              <p className="chunk-text">{chunk.text || payload.text}</p>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {/* Loading Indicator */}
        {loading && (
          <div className="message-row ai-row">
            <div className="avatar ai-avatar">
              <img src="/nastp_logo.png" alt="NASTP" className="avatar-img spinning-logo" />
            </div>
            <div className="message-content-wrapper">
              <div className="message-header">
                <span className="sender-name">NASTP Advisor AI</span>
                <span className="model-badge">Thinking...</span>
              </div>
              <div className="message-bubble glass-panel ai-bubble loading-bubble">
                <div className="dot-flashing"></div>
                <p>Retrieving course catalog & synthesizing recommendation...</p>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Fixed Bottom Input Bar */}
      <div className="input-bar-container">
        <div className="input-wrapper glass-panel">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            placeholder="Ask about courses, syllabi, professors, grading, or student reviews..."
            rows={1}
            className="chat-textarea"
          />

          <div className="input-actions">
            <button
              onClick={clearChat}
              title="Clear Conversation"
              className="action-btn text-btn"
            >
              <Trash2 size={16} />
            </button>

            <button
              onClick={() => handleSend()}
              disabled={!query.trim() || loading}
              className={`send-btn ${query.trim() && !loading ? 'active' : ''}`}
            >
              <Send size={16} />
            </button>
          </div>
        </div>
        <p className="disclaimer-note">
          NASTP RAG Assistant indexes verified course syllabi and matched student reviews. Always verify prerequisites with department guidelines.
        </p>
      </div>

      {/* Modal */}
      {modalCourseCode && (
        <CourseDetailModal
          courseCode={modalCourseCode}
          onClose={() => setModalCourseCode(null)}
        />
      )}
    </div>
  );
};

export default ChatInterface;
