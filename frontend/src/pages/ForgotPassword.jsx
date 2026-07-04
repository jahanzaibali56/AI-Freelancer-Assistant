import React from "react";
import { useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api.js';

export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [token, setToken] = useState('');

  const submit = async (event) => {
    event.preventDefault();
    setMessage('');
    const response = await api.post('/auth/forgot-password', { email });
    setMessage(response.data.message);
    setToken(response.data.reset_token_for_testing || '');
  };

  return (
    <main className="auth-page">
      <section className="auth-card">
        <h1>Forgot Password</h1>
        <p>Enter your email to generate a reset token for testing.</p>
        <form onSubmit={submit}>
          <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <button type="submit">Send Reset Request</button>
        </form>
        {message && <div className="message success">{message}</div>}
        {token && <div className="token-box">Testing Reset Token: {token}</div>}
        <div className="auth-links">
          <Link to="/login">Back to login</Link>
        </div>
      </section>
    </main>
  );
}
