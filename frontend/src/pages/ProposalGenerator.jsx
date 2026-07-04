import React from "react";
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api.js';

const emptyForm = {
  client_name: '', project_title: '', project_description: '', skills: '', budget: '', timeline: '', tone: 'Professional', content: ''
};

export default function ProposalGenerator() {
  const [form, setForm] = useState(emptyForm);
  const [proposals, setProposals] = useState([]);
  const [selected, setSelected] = useState(null);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const load = async () => {
    const res = await api.get('/proposals');
    setProposals(res.data.proposals);
  };

  useEffect(() => { load(); }, []);

  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const generate = async (e) => {
    e.preventDefault();
    setLoading(true); setMessage('');
    try {
      const res = await api.post('/proposals/generate', form);
      setForm(res.data.proposal);
      setSelected(res.data.proposal.id);
      setMessage('Proposal generated and saved successfully.');
      await load();
    } catch (err) {
      setMessage(err.response?.data?.message || 'Failed to generate proposal.');
    } finally { setLoading(false); }
  };

  const saveEdit = async () => {
    if (!selected) return setMessage('Select or generate a proposal first.');
    const res = await api.put(`/proposals/${selected}`, form);
    setForm(res.data.proposal);
    setMessage('Proposal updated successfully.');
    await load();
  };

  const deleteItem = async (id) => {
    await api.delete(`/proposals/${id}`);
    if (selected === id) { setSelected(null); setForm(emptyForm); }
    setMessage('Proposal deleted.');
    await load();
  };

  const regenerate = async (id) => {
    const res = await api.post(`/proposals/${id}/regenerate`);
    setForm(res.data.proposal);
    setSelected(id);
    setMessage('Proposal regenerated.');
    await load();
  };

  const copyText = async () => {
    await navigator.clipboard.writeText(form.content || '');
    setMessage('Proposal copied to clipboard.');
  };


  const exportPdf = async () => {
    if (!selected) return;
    const res = await api.get(`/proposals/${selected}/export-pdf`, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = `proposals_${selected}.pdf`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  };

  const openItem = (proposal) => { setSelected(proposal.id); setForm(proposal); };

  return (
    <main className="module-page">
      <div className="module-header">
        <div><h1>Proposal Generator</h1><p>Create, edit, save, copy, regenerate, delete, and export proposals.</p></div>
        <Link className="link-button" to="/dashboard">Back to Dashboard</Link>
      </div>
      <section className="module-grid">
        <form className="panel module-form" onSubmit={generate}>
          <input name="client_name" placeholder="Client Name" value={form.client_name || ''} onChange={change} />
          <input name="project_title" placeholder="Project Title" value={form.project_title || ''} onChange={change} />
          <textarea name="project_description" placeholder="Project Description" value={form.project_description || ''} onChange={change} />
          <input name="skills" placeholder="Skills" value={form.skills || ''} onChange={change} />
          <input name="budget" placeholder="Budget" value={form.budget || ''} onChange={change} />
          <input name="timeline" placeholder="Timeline" value={form.timeline || ''} onChange={change} />
          <select name="tone" value={form.tone || 'Professional'} onChange={change}>
            <option>Professional</option><option>Friendly</option><option>Persuasive</option><option>Formal</option>
          </select>
          <button type="submit" disabled={loading}>{loading ? 'Generating...' : 'Generate with AI'}</button>
          <button type="button" onClick={saveEdit}>Save Edit</button>
        </form>

        <article className="panel output-panel">
          <h2>Generated Proposal</h2>
          <textarea className="content-output" name="content" value={form.content || ''} onChange={change} placeholder="Generated proposal will appear here." />
          <div className="action-row">
            <button onClick={copyText}>Copy</button>
            {selected && <button onClick={() => regenerate(selected)}>Regenerate</button>}
            {selected && <button onClick={exportPdf}>Export PDF</button>}
          </div>
          {message && <p className="message success">{message}</p>}
        </article>
      </section>

      <section className="panel history-panel">
        <h2>Proposal History</h2>
        <div className="history-list">
          {proposals.length === 0 && <p>No proposals yet.</p>}
          {proposals.map((item) => (
            <div className="history-item" key={item.id}>
              <div onClick={() => openItem(item)}><strong>{item.project_title}</strong><span>{item.client_name} • {item.tone}</span></div>
              <button onClick={() => deleteItem(item.id)}>Delete</button>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
