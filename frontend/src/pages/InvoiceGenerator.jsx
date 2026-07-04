import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api.js';

const initialForm = {
  client_name: '', client_email: '', project_title: '', services: '', amount: '', due_date: '', tax: '0'
};

export default function InvoiceGenerator() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initialForm);
  const [invoice, setInvoice] = useState(null);
  const [invoices, setInvoices] = useState([]);
  const [message, setMessage] = useState('');

  const loadInvoices = async () => {
    const response = await api.get('/invoices');
    setInvoices(response.data.invoices || []);
  };
  useEffect(() => { loadInvoices().catch(() => {}); }, []);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const generateInvoice = async (e) => {
    e.preventDefault();
    setMessage('');
    try {
      const response = await api.post('/invoices/generate', form);
      setInvoice(response.data.invoice);
      setMessage('Invoice generated successfully.');
      loadInvoices();
    } catch (error) {
      setMessage(error.response?.data?.message || 'Failed to generate invoice.');
    }
  };

  const downloadPdf = async (id) => {
    const response = await api.get(`/invoices/${id}/export-pdf`, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `invoice_${id}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <main className="page-wrap">
      <header className="page-header">
        <div>
          <h1>Invoice Generator</h1>
          <p>Create invoices and download them as PDF.</p>
        </div>
        <button className="dark-btn" onClick={() => navigate('/dashboard')}>Back to Dashboard</button>
      </header>

      <section className="two-column">
        <form className="card form-card" onSubmit={generateInvoice}>
          <input name="client_name" placeholder="Client Name" value={form.client_name} onChange={handleChange} />
          <input name="client_email" placeholder="Client Email" value={form.client_email} onChange={handleChange} />
          <input name="project_title" placeholder="Project Title" value={form.project_title} onChange={handleChange} />
          <textarea name="services" placeholder="Services" value={form.services} onChange={handleChange} rows="5" />
          <input name="amount" type="number" placeholder="Amount" value={form.amount} onChange={handleChange} />
          <input name="due_date" type="date" value={form.due_date} onChange={handleChange} />
          <input name="tax" type="number" placeholder="Tax %" value={form.tax} onChange={handleChange} />
          <button type="submit">Generate Invoice</button>
        </form>

        <section className="card result-card">
          <h2>Invoice Preview</h2>
          {invoice ? (
            <div className="preview-box">
              <p><strong>Invoice:</strong> {invoice.invoice_number}</p>
              <p><strong>Client:</strong> {invoice.client_name}</p>
              <p><strong>Project:</strong> {invoice.project_title}</p>
              <p><strong>Amount:</strong> ${invoice.amount}</p>
              <p><strong>Tax:</strong> {invoice.tax}%</p>
              <p><strong>Total:</strong> ${invoice.total_amount}</p>
              <p><strong>Due Date:</strong> {invoice.due_date}</p>
              <button onClick={() => downloadPdf(invoice.id)}>Download PDF</button>
            </div>
          ) : <p>Generated invoice will appear here.</p>}
          {message && <p className="notice">{message}</p>}
        </section>
      </section>

      <section className="card history-card">
        <h2>Invoice History</h2>
        {invoices.length === 0 && <p>No invoices yet.</p>}
        {invoices.map((item) => (
          <article className="history-item" key={item.id}>
            <h3>{item.invoice_number}</h3>
            <p>{item.client_name} — {item.project_title} — ${item.total_amount}</p>
            <button onClick={() => downloadPdf(item.id)}>Download PDF</button>
          </article>
        ))}
      </section>
    </main>
  );
}
