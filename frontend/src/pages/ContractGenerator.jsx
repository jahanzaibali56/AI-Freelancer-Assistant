import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api.js';

const initialForm = {
  client_details: '', freelancer_details: '', project_scope: '', timeline: '', payment_terms: '', terms_conditions: ''
};

export default function ContractGenerator() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initialForm);
  const [contract, setContract] = useState(null);
  const [contracts, setContracts] = useState([]);
  const [message, setMessage] = useState('');

  const loadContracts = async () => {
    const response = await api.get('/contracts');
    setContracts(response.data.contracts || []);
  };
  useEffect(() => { loadContracts().catch(() => {}); }, []);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const generateContract = async (e) => {
    e.preventDefault();
    setMessage('');
    try {
      const response = await api.post('/contracts/generate', form);
      setContract(response.data.contract);
      setMessage('Contract generated successfully.');
      loadContracts();
    } catch (error) {
      setMessage(error.response?.data?.message || 'Failed to generate contract.');
    }
  };

  const downloadPdf = async (id) => {
    const response = await api.get(`/contracts/${id}/export-pdf`, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `contract_${id}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <main className="page-wrap">
      <header className="page-header">
        <div>
          <h1>Contract Generator</h1>
          <p>Create AI-generated freelance contracts and export as PDF.</p>
        </div>
        <button className="dark-btn" onClick={() => navigate('/dashboard')}>Back to Dashboard</button>
      </header>

      <section className="two-column">
        <form className="card form-card" onSubmit={generateContract}>
          <textarea name="client_details" placeholder="Client Details" value={form.client_details} onChange={handleChange} rows="3" />
          <textarea name="freelancer_details" placeholder="Freelancer Details" value={form.freelancer_details} onChange={handleChange} rows="3" />
          <textarea name="project_scope" placeholder="Project Scope" value={form.project_scope} onChange={handleChange} rows="4" />
          <input name="timeline" placeholder="Timeline" value={form.timeline} onChange={handleChange} />
          <textarea name="payment_terms" placeholder="Payment Terms" value={form.payment_terms} onChange={handleChange} rows="3" />
          <textarea name="terms_conditions" placeholder="Terms & Conditions" value={form.terms_conditions} onChange={handleChange} rows="4" />
          <button type="submit">Generate Contract</button>
        </form>

        <section className="card result-card">
          <h2>AI Generated Contract</h2>
          <textarea readOnly value={contract?.contract_content || ''} placeholder="Generated contract will appear here." rows="18" />
          {contract && <button onClick={() => downloadPdf(contract.id)}>Export PDF</button>}
          {message && <p className="notice">{message}</p>}
        </section>
      </section>

      <section className="card history-card">
        <h2>Contract History</h2>
        {contracts.length === 0 && <p>No contracts yet.</p>}
        {contracts.map((item) => (
          <article className="history-item" key={item.id}>
            <h3>Contract #{item.id}</h3>
            <p>{item.project_scope?.slice(0, 180)}...</p>
            <button onClick={() => downloadPdf(item.id)}>Export PDF</button>
          </article>
        ))}
      </section>
    </main>
  );
}
