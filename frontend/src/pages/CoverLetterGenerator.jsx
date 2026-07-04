import React from "react";
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api.js';

const emptyForm = { job_title: '', company_name: '', experience: '', skills: '', portfolio_url: '', content: '' };

export default function CoverLetterGenerator() {
  const [form, setForm] = useState(emptyForm);
  const [letters, setLetters] = useState([]);
  const [selected, setSelected] = useState(null);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const load = async () => {
    const res = await api.get('/cover-letters');
    setLetters(res.data.cover_letters);
  };
  useEffect(() => { load(); }, []);
  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const generate = async (e) => {
    e.preventDefault(); setLoading(true); setMessage('');
    try {
      const res = await api.post('/cover-letters/generate', form);
      setForm(res.data.cover_letter); setSelected(res.data.cover_letter.id);
      setMessage('Cover letter generated and saved successfully.'); await load();
    } catch (err) { setMessage(err.response?.data?.message || 'Failed to generate cover letter.'); }
    finally { setLoading(false); }
  };

  const saveEdit = async () => {
    if (!selected) return setMessage('Select or generate a cover letter first.');
    const res = await api.put(`/cover-letters/${selected}`, form);
    setForm(res.data.cover_letter); setMessage('Cover letter updated successfully.'); await load();
  };

  const deleteItem = async (id) => {
    await api.delete(`/cover-letters/${id}`);
    if (selected === id) { setSelected(null); setForm(emptyForm); }
    setMessage('Cover letter deleted.'); await load();
  };

  const regenerate = async (id) => {
    const res = await api.post(`/cover-letters/${id}/regenerate`);
    setForm(res.data.cover_letter); setSelected(id); setMessage('Cover letter regenerated.'); await load();
  };

  const copyText = async () => { await navigator.clipboard.writeText(form.content || ''); setMessage('Cover letter copied to clipboard.'); };

  const exportPdf = async () => {
    if (!selected) return;
    const res = await api.get(`/cover-letters/${selected}/export-pdf`, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = `cover_letters_${selected}.pdf`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  };

  const openItem = (letter) => { setSelected(letter.id); setForm(letter); };

  return (
    <main className="module-page">
      <div className="module-header">
        <div><h1>Cover Letter Generator</h1><p>Generate professional cover letters with AI and save history.</p></div>
        <Link className="link-button" to="/dashboard">Back to Dashboard</Link>
      </div>
      <section className="module-grid">
        <form className="panel module-form" onSubmit={generate}>
          <input name="job_title" placeholder="Job Title" value={form.job_title || ''} onChange={change} />
          <input name="company_name" placeholder="Company Name" value={form.company_name || ''} onChange={change} />
          <textarea name="experience" placeholder="Experience" value={form.experience || ''} onChange={change} />
          <input name="skills" placeholder="Skills" value={form.skills || ''} onChange={change} />
          <input name="portfolio_url" placeholder="Portfolio URL" value={form.portfolio_url || ''} onChange={change} />
          <button type="submit" disabled={loading}>{loading ? 'Generating...' : 'Generate with AI'}</button>
          <button type="button" onClick={saveEdit}>Save Edit</button>
        </form>
        <article className="panel output-panel">
          <h2>Generated Cover Letter</h2>
          <textarea className="content-output" name="content" value={form.content || ''} onChange={change} placeholder="Generated cover letter will appear here." />
          <div className="action-row">
            <button onClick={copyText}>Copy</button>
            {selected && <button onClick={() => regenerate(selected)}>Regenerate</button>}
            {selected && <button onClick={exportPdf}>Export PDF</button>}
          </div>
          {message && <p className="message success">{message}</p>}
        </article>
      </section>
      <section className="panel history-panel">
        <h2>Cover Letter History</h2>
        <div className="history-list">
          {letters.length === 0 && <p>No cover letters yet.</p>}
          {letters.map((item) => (
            <div className="history-item" key={item.id}>
              <div onClick={() => openItem(item)}><strong>{item.job_title}</strong><span>{item.company_name}</span></div>
              <button onClick={() => deleteItem(item.id)}>Delete</button>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
