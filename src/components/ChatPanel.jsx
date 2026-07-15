import { useState } from 'react';

function ChatPanel({ onSubmit, agentResponse, chatHistory }) {
  const [message, setMessage] = useState('');
  const toolCalls = Array.isArray(agentResponse?.tool_calls) ? agentResponse.tool_calls : [];
  const createdInteractions = Array.isArray(agentResponse?.created_interactions)
    ? agentResponse.created_interactions
    : [];
  const history = Array.isArray(chatHistory) ? chatHistory : [];

  const handleSubmit = (event) => {
    event.preventDefault();
    if (!message.trim()) return;
    onSubmit(message);
    setMessage('');
  };

  return (
    <div className="chat-panel">
      <form onSubmit={handleSubmit} className="chat-form">
        <textarea
          rows="3"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Try: log a call with Dr. Patel or suggest the next action"
        />
        <button className="primary-btn" type="submit">Send to agent</button>
      </form>

      {history.length > 0 && (
        <div className="chat-history">
          <h3>Conversation</h3>
          <div className="history-list">
            {history.map((entry, index) => (
              <div key={index} className={`history-entry ${entry.role}`}>
                <span className="history-role">{entry.role === 'user' ? 'You' : 'Assistant'}</span>
                <p>{entry.text}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {agentResponse && (
        <div className="response-box">
          <h3>Agent response</h3>
          <p>{typeof agentResponse === 'string' ? agentResponse : agentResponse.response || JSON.stringify(agentResponse)}</p>

          {toolCalls.length > 0 && (
            <div>
              <strong>Executed tools:</strong>
              <ul>
                {toolCalls.map((tool, index) => (
                  <li key={index}>{tool.name}</li>
                ))}
              </ul>
            </div>
          )}

          {createdInteractions.length > 0 && (
            <div>
              <strong>Created interactions:</strong>
              <ul>
                {createdInteractions.map((interaction) => (
                  <li key={interaction.id}>{interaction.title} ({interaction.hcp_name})</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default ChatPanel;
