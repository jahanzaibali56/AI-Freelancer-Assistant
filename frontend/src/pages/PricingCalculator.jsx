import React from "react";
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api.js';

const emptyForm = {
  hourly_rate: '', estimated_hours: '', project_complexity: 'Medium', urgency: 'Normal', additional_charges: '0', tax: '0'
};

export default function PricingCalculator() {
  const [form, setForm] = useState(emptyForm);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const load = async () => {
    const res = await api.get('/pricing');
    setHistory(res.data.pricing_history);
  };

  useEffect(() => { load(); }, []);
  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const calculate = async (e) => {
    e.preventDefault();
    setLoading(true); setMessage('');
    try {
      const res = await api.post('/pricing/calculate', form);
      setResult(res.data.pricing);
      setMessage('Pricing calculated and saved successfully.');
      await load();
    } catch (err) {
      setMessage(err.response?.data?.message || 'Failed to calculate pricing.');
    } finally { setLoading(false); }
  };

  const openItem = (item) => {
    setResult(item);
    setForm({
      hourly_rate: item.hourly_rate, estimated_hours: item.estimated_hours,
      project_complexity: item.project_complexity, urgency: item.urgency,
      additional_charges: item.additional_charges, tax: item.tax
    });
  };

  return (
    <main className="module-page">
      <div className="module-header">
        <div><h1>Smart Pricing Calculator</h1><p>Estimate freelance project pricing with complexity, urgency, tax, and AI suggestions.</p></div>
        <Link className="link-button" to="/dashboard">Back to Dashboard</Link>
      </div>

      <section className="module-grid">
        <form className="panel module-form" onSubmit={calculate}>
          <input name="hourly_rate" type="number" step="0.01" placeholder="Hourly Rate" value={form.hourly_rate || ''} onChange={change} />
          <input name="estimated_hours" type="number" step="0.01" placeholder="Estimated Hours" value={form.estimated_hours || ''} onChange={change} />
          <select name="project_complexity" value={form.project_complexity || 'Medium'} onChange={change}>
            <option>Low</option><option>Medium</option><option>High</option><option>Expert</option>
          </select>
          <select name="urgency" value={form.urgency || 'Normal'} onChange={change}>
            <option>Normal</option><option>Fast</option><option>Urgent</option>
          </select>
          <input name="additional_charges" type="number" step="0.01" placeholder="Additional Charges" value={form.additional_charges || ''} onChange={change} />
          <input name="tax" type="number" step="0.01" placeholder="Tax % Optional" value={form.tax || ''} onChange={change} />
          <button type="submit" disabled={loading}>{loading ? 'Calculating...' : 'Calculate Smart Price'}</button>
        </form>

        <article className="panel output-panel">
          <h2>Pricing Suggestions</h2>
          {!result && <p>Pricing result will appear here.</p>}
          {result && <div className="pricing-result">
            <h3>Suggested Price</h3><strong>${Number(result.suggested_price).toFixed(2)}</strong>
            <h3>Recommended Delivery Time</h3><p>{result.recommended_delivery_time}</p>
            <h3>Market Analysis</h3><pre>{result.market_analysis}</pre>
            <h3>Service Improvement Tips</h3><pre>{result.service_improvement_tips}</pre>
          </div>}
          {message && <p className="message success">{message}</p>}
        </article>
      </section>

      <section className="panel history-panel">
        <h2>Pricing History</h2>
        <div className="history-list">
          {history.length === 0 && <p>No pricing history yet.</p>}
          {history.map((item) => (
            <div className="history-item" key={item.id}>
              <div onClick={() => openItem(item)}><strong>${Number(item.suggested_price).toFixed(2)}</strong><span>{item.project_complexity} • {item.urgency} • {item.estimated_hours} hours</span></div>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
