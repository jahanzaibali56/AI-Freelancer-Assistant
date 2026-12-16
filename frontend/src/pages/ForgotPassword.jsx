import React, { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import api, { apiErrorMessage } from '../api.js';

export default function ForgotPassword() {
  const [params, setParams] = useSearchParams();
  const token = params.get('token');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [finished, setFinished] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setSubmitting(true);
    setMessage('');
    setError('');
    try {
      const response = token
        ? await api.post('/auth/reset-password', { token, new_password: password })
        : await api.post('/auth/forgot-password', { email });
      setMessage(response.data.message);
      if (token) {
        setFinished(true);
        setPassword('');
        setParams({}, { replace: true });
      }
    } catch (failure) {
      setError(apiErrorMessage(failure, 'Password reset failed.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="auth-page">
      <section className="auth-card">
        <h1>{token || finished ? 'Reset Password' : 'Forgot Password'}</h1>
        {!finished && (
          <form onSubmit={submit}>
            {token ? (
              <input type="password" placeholder="New Password" autoComplete="new-password" required minLength={6}
                value={password} onChange={(event) => setPassword(event.target.value)} />
            ) : (
              <input type="email" placeholder="Email" autoComplete="email" required maxLength={150}
                value={email} onChange={(event) => setEmail(event.target.value)} />
            )}
            <button type="submit" disabled={submitting}>{token ? 'Reset Password' : 'Send Reset Request'}</button>
          </form>
        )}
        {message && <div className="message success" role="status">{message}</div>}
        {error && <div className="message error" role="alert">{error}</div>}
        <div className="auth-links">
          <Link to="/login">Back to login</Link>
          {token && <Link to="/forgot-password" onClick={() => setError('')}>Request a new link</Link>}
        </div>
      </section>
    </main>
  );
}
