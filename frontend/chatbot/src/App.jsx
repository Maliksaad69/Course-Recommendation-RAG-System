import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import ChatInterface from './components/ChatInterface';
import CourseCatalog from './components/CourseCatalog';
import BackendStats from './components/BackendStats';
import './App.css';

import { API_BASE_URL } from './config';

import ErrorBoundary from './components/ErrorBoundary';

function App() {
  const [activeTab, setActiveTab] = useState('chat'); // 'chat' | 'catalog' | 'stats'
  const [selectedProvider, setSelectedProvider] = useState('auto');
  const [stats, setStats] = useState({
    status: 'connecting',
    total_courses: 0,
    total_reviews: 0,
    qdrant_url: 'http://localhost:6333',
    mistral_available: false,
    groq_available: false,
  });

  const fetchStats = () => {
    fetch(`${API_BASE_URL}/stats`)
      .then((res) => {
        if (!res.ok) throw new Error('API server unreachable');
        return res.json();
      })
      .then((data) => {
        setStats(data);
      })
      .catch((err) => {
        console.warn('Backend server offline or starting:', err);
        setStats((prev) => ({ ...prev, status: 'offline' }));
      });
  };

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchStats, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <ErrorBoundary>
      <div className="app-main-layout">
        {/* Top Navbar */}
        <Navbar
          activeTab={activeTab}
          setActiveTab={setActiveTab}
          stats={stats}
          selectedProvider={selectedProvider}
          setSelectedProvider={setSelectedProvider}
        />

        {/* Main Content Area */}
        <main className="app-content-body">
          {activeTab === 'chat' && (
            <ChatInterface
              selectedProvider={selectedProvider}
              setSelectedProvider={setSelectedProvider}
            />
          )}

          {activeTab === 'catalog' && <CourseCatalog />}

          {activeTab === 'stats' && (
            <BackendStats stats={stats} refreshStats={fetchStats} />
          )}
        </main>
      </div>
    </ErrorBoundary>
  );
}

export default App;
