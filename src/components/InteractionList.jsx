function InteractionList({ items }) {
  if (!items.length) {
    return <p className="empty-state">No interactions saved yet.</p>;
  }

  return (
    <div className="interaction-list">
      {items.map((item) => (
        <article key={item.id} className="interaction-card">
          <div className="interaction-meta">
            <strong>{item.title}</strong>
            <span>{item.interaction_type}</span>
          </div>
          <p>{item.summary || item.notes}</p>
          <div className="interaction-footer">
            <span>{item.hcp_name}</span>
            <span>{item.priority}</span>
          </div>
        </article>
      ))}
    </div>
  );
}

export default InteractionList;
