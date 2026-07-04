import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api.js';

const initialForm = { client_message: '', reply_tone: 'Professional' };

export default function ClientReplyGenerator() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initialForm);
  const [reply, setReply] = useState(null);
  const [history, setHistory] = useState([]);
  const [message, setMessage] = useState('');

  const loadHistory = async () => {
    const response = await api.get('/client-replies');
    setHistory(response.data.client_replies || []);
  };

  useEffect(() => { loadHistory().catch(() => {}); }, []);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const generateReply = async (e) => {
    e.preventDefault();
    setMessage('');
    try {
      const response = await api.post('/client-replies/generate', form);
      setReply(response.data.reply);
      setMessage('Client reply generated and saved successfully.');
      loadHistory();
    } catch (error) {
      setMessage(error.response?.data?.message || 'Failed to generate client reply.');
    }
  };

  const copyText = async () => {
    if (reply?.generated_reply) {
      await navigator.clipboard.writeText(reply.generated_reply);
      setMessage('Reply copied to clipboard.');
    }
  };

  const deleteReply = async (id) => {
    await api.delete(`/client-replies/${id}`);
    loadHistory();
  };

  return (
    <main className="page-wrap">
      <header className="page-header">
        <div>
          <h1>Client Reply Generator</h1>
          <p>Generate professional client responses with tone selection.</p>
        </div>
        <button className="dark-btn" onClick={() => navigate('/dashboard')}>Back to Dashboard</button>
      </header>

      <section className="two-column">
        <form className="card form-card" onSubmit={generateReply}>
          <textarea name="client_message" placeholder="Paste client message here" value={form.client_message} onChange={handleChange} rows="8" />
          <select name="reply_tone" value={form.reply_tone} onChange={handleChange}>
            <option>Professional</option>
            <option>Friendly</option>
            <option>Apologetic</option>
            <option>Confident</option>
            <option>Persuasive</option>
          </select>
          <button type="submit">Generate Reply</button>
        </form>

        <section className="card result-card">
          <h2>AI Generated Reply</h2>
          <textarea readOnly value={reply?.generated_reply || ''} placeholder="Generated reply will appear here." rows="14" />
          <div className="button-row"><button onClick={copyText}>Copy Response</button></div>
          {message && <p className="notice">{message}</p>}
        </section>
      </section>

      <section className="card history-card">
        <h2>Saved Responses</h2>
        {history.length === 0 && <p>No replies saved yet.</p>}
        {history.map((item) => (
          <article className="history-item" key={item.id}>
            <h3>{item.reply_tone} Reply</h3>
            <p>{item.generated_reply}</p>
            <button onClick={() => deleteReply(item.id)}>Delete</button>
          </article>
        ))}
      </section>
    </main>
  );
}
