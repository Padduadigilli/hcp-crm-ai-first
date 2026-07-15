function InteractionForm({ formData, setFormData, onSubmit }) {
  return (
    <form className="form-grid" onSubmit={onSubmit}>
      <label>
        Title
        <input
          value={formData.title}
          onChange={(e) => setFormData({ ...formData, title: e.target.value })}
          placeholder="e.g. Follow-up with Dr. Patel"
          required
        />
      </label>

      <label>
        HCP Name
        <input
          value={formData.hcp_name}
          onChange={(e) => setFormData({ ...formData, hcp_name: e.target.value })}
          placeholder="Dr. Patel"
          required
        />
      </label>

      <label>
        Interaction Type
        <select
          value={formData.interaction_type}
          onChange={(e) => setFormData({ ...formData, interaction_type: e.target.value })}
        >
          <option value="call">Call</option>
          <option value="email">Email</option>
          <option value="meeting">Meeting</option>
          <option value="visit">Visit</option>
        </select>
      </label>

      <label>
        Priority
        <select
          value={formData.priority}
          onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
        >
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
      </label>

      <label className="full-width">
        Notes
        <textarea
          rows="4"
          value={formData.notes}
          onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
          placeholder="Capture details from the conversation..."
        />
      </label>

      <button className="primary-btn full-width" type="submit">Save interaction</button>
    </form>
  );
}

export default InteractionForm;
