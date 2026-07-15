import { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { createInteraction, fetchInteractions, runAgentChat } from './features/interactionsSlice';
import InteractionForm from './components/InteractionForm';
import InteractionList from './components/InteractionList';
import ChatPanel from './components/ChatPanel';

function App() {
  const dispatch = useDispatch();
  const { items, loading, error, agentResponse, chatHistory } = useSelector((state) => state.interactions);
  const [formData, setFormData] = useState({
    title: '',
    hcp_name: '',
    interaction_type: 'call',
    notes: '',
    priority: 'medium',
    source: 'form',
  });
  const [activeMode, setActiveMode] = useState('form');

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  const handleSubmit = (event) => {
    event.preventDefault();
    dispatch(createInteraction(formData));
    setFormData({
      title: '',
      hcp_name: '',
      interaction_type: 'call',
      notes: '',
      priority: 'medium',
      source: 'form',
    });
  };

  const handleChatSubmit = (message) => {
    dispatch(runAgentChat(message));
  };

  return (
    <div className="app-shell">
      <header className="hero">
        <div>
          <p className="eyebrow">AI-first CRM</p>
          <h1>Log interactions and let the assistant suggest the next best action.</h1>
          <p className="subtext">Built as a local demo with React, Redux, FastAPI, SQLAlchemy, and LangGraph.</p>
        </div>
      </header>

      <div className="mode-toggle">
        <button type="button" className={activeMode === 'form' ? 'active' : ''} onClick={() => setActiveMode('form')}>
          Structured form
        </button>
        <button type="button" className={activeMode === 'chat' ? 'active' : ''} onClick={() => setActiveMode('chat')}>
          Conversational chat
        </button>
      </div>

      <main className="layout-grid">
        <section className="card">
          <div className="card-header">
            <h2>Log Interaction</h2>
            <span className="badge">Structured form</span>
          </div>
          {activeMode === 'form' ? (
            <InteractionForm formData={formData} setFormData={setFormData} onSubmit={handleSubmit} />
          ) : (
            <p className="subtext">Switch to the conversation panel to log interactions using natural language.</p>
          )}
        </section>

        <section className="card">
          <div className="card-header">
            <h2>Coach Chat</h2>
            <span className="badge">Conversational AI</span>
          </div>
          {activeMode === 'chat' ? (
            <ChatPanel onSubmit={handleChatSubmit} agentResponse={agentResponse} chatHistory={chatHistory} />
          ) : (
            <p className="subtext">Switch to the chat mode to log an HCP interaction by describing it naturally.</p>
          )}
        </section>

        <section className="card wide-card">
          <div className="card-header">
            <h2>Recent Interactions</h2>
            <span className="badge">{items.length} items</span>
          </div>
          {loading && <p>Loading interactions...</p>}
          {error && <p className="error">{error}</p>}
          {!loading && <InteractionList items={items} />}
        </section>
      </main>
    </div>
  );
}

export default App;
