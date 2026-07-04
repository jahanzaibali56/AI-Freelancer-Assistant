import React from "react";
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api.js';

const emptyForm = {
  service_category: '', skills: '', experience_level: 'Beginner', delivery_time: '', features: '', revisions: '', description: '', seo_keywords: '', faq_suggestions: ''
};

export default function GigDescriptionGenerator() {
  const [form, setForm] = useState(emptyForm);
  const [gigs, setGigs] = useState([]);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const load = async () => {
    const res = await api.get('/gigs');
    setGigs(res.data.gigs);
  };

  useEffect(() => { load(); }, []);
  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const generate = async (e) => {
    e.preventDefault();
    setLoading(true); setMessage('');
    try {
      const res = await api.post('/gigs/generate', form);
      setForm(res.data.gig);
      setMessage('Gig description generated and saved successfully.');
      await load();
    } catch (err) {
      setMessage(err.response?.data?.message || 'Failed to generate gig description.');
    } finally { setLoading(false); }
  };

  const deleteItem = async (id) => {
    await api.delete(`/gigs/${id}`);
    setMessage('Gig description deleted.');
    await load();
  };

  const copyText = async () => {
    await navigator.clipboard.writeText(`${form.description || ''}\n\nSEO Keywords:\n${form.seo_keywords || ''}\n\nFAQ Suggestions:\n${form.faq_suggestions || ''}`);
    setMessage('Gig content copied to clipboard.');
  };

  const openItem = (gig) => setForm(gig);

  return (
    <main className="module-page">
      <div className="module-header">
        <div><h1>Gig Description Generator</h1><p>Create AI-powered gig descriptions, SEO keywords, and FAQ suggestions.</p></div>
        <Link className="link-button" to="/dashboard">Back to Dashboard</Link>
      </div>

      <section className="module-grid">
        <form className="panel module-form" onSubmit={generate}>
          <input name="service_category" placeholder="Service Category" value={form.service_category || ''} onChange={change} />
          <input name="skills" placeholder="Skills" value={form.skills || ''} onChange={change} />
          <select name="experience_level" value={form.experience_level || 'Beginner'} onChange={change}>
            <option>Beginner</option><option>Intermediate</option><option>Expert</option>
          </select>
          <input name="delivery_time" placeholder="Delivery Time" value={form.delivery_time || ''} onChange={change} />
          <textarea name="features" placeholder="Features" value={form.features || ''} onChange={change} />
          <input name="revisions" placeholder="Revisions" value={form.revisions || ''} onChange={change} />
          <button type="submit" disabled={loading}>{loading ? 'Generating...' : 'Generate Gig with AI'}</button>
        </form>

        <article className="panel output-panel">
          <h2>Generated Gig</h2>
          <textarea className="content-output" name="description" value={form.description || ''} onChange={change} placeholder="AI generated description will appear here." />
          <h3>SEO Keywords</h3>
          <textarea name="seo_keywords" value={form.seo_keywords || ''} onChange={change} placeholder="SEO keywords will appear here." />
          <h3>FAQ Suggestions</h3>
          <textarea name="faq_suggestions" value={form.faq_suggestions || ''} onChange={change} placeholder="FAQ suggestions will appear here." />
          <div className="action-row"><button onClick={copyText}>Copy Gig Content</button></div>
          {message && <p className="message success">{message}</p>}
        </article>
      </section>

      <section className="panel history-panel">
        <h2>Gig History</h2>
        <div className="history-list">
          {gigs.length === 0 && <p>No gig descriptions yet.</p>}
          {gigs.map((item) => (
            <div className="history-item" key={item.id}>
              <div onClick={() => openItem(item)}><strong>{item.service_category}</strong><span>{item.experience_level} • {item.delivery_time}</span></div>
              <button onClick={() => deleteItem(item.id)}>Delete</button>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
