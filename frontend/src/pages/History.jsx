import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api.js';

const labels = {
  proposals: 'Proposal History',
  cover_letters: 'Cover Letter History',
  invoices: 'Invoice History',
  contracts: 'Contract History',
  gigs: 'Gig History',
  pricing: 'Pricing History',
  client_replies: 'Client Reply History',
};

export default function History() {
  const [history, setHistory] = useState({});
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');

  useEffect(() => {
    async function load() {
      try {
        const response = await api.get('/history');
        setHistory(response.data.history || {});
      } catch (error) {
        setMessage(error.response?.data?.message || 'Failed to load history.');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return (
    <main className="page-wrap">
      <header className="page-header">
        <div>
          <h1>Document History</h1>
          <p>View saved proposals, cover letters, invoices, contracts, gigs, pricing, and replies.</p>
        </div>
        <Link className="link-button" to="/dashboard">Back to Dashboard</Link>
      </header>

      {message && <div className="message error">{message}</div>}
      {loading ? <div className="loading-box">Loading history...</div> : (
        <section className="history-grid">
          {Object.entries(labels).map(([key, title]) => (
            <article className="card history-section" key={key}>
              <h2>{title}</h2>
              {(history[key] || []).length === 0 && <p className="muted">No records found.</p>}
              {(history[key] || []).slice(0, 8).map((item) => (
                <div className="mini-history" key={`${key}-${item.id}`}>
                  <strong>{item.title}</strong>
                  <span>{String(item.subtitle || '').slice(0, 90)}</span>
                  <small>{item.created_at}</small>
                </div>
              ))}
            </article>
          ))}
        </section>
      )}
    </main>
  );
}
