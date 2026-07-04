import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api.js';
import { applyLanguage } from '../i18n.js';

export default function Settings() {
  const [form, setForm] = useState({
    theme: 'Light',
    api_provider: 'Gemini',
    api_key_label: 'Stored in backend .env',
    notifications_enabled: true,
    language: 'English'
  });

  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const applyTheme = (theme) => {
    document.body.classList.remove('light-theme', 'dark-theme');
    if (theme === 'Dark') {
      document.body.classList.add('dark-theme');
    } else if (theme === 'System') {
      const dark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
      document.body.classList.add(dark ? 'dark-theme' : 'light-theme');
    } else {
      document.body.classList.add('light-theme');
    }
    localStorage.setItem('theme', theme);
  };

  const applySelectedLanguage = (language) => {
    localStorage.setItem('language', language);
    window.dispatchEvent(new CustomEvent('language-change', { detail: language }));
    setTimeout(() => applyLanguage(language), 50);
  };

  useEffect(() => {
    async function load() {
      try {
        const response = await api.get('/settings');
        const settings = response.data.settings || {};
        const loadedForm = {
          theme: settings.theme || localStorage.getItem('theme') || 'Light',
          api_provider: settings.api_provider || 'Gemini',
          api_key_label: settings.api_key_label || 'Stored in backend .env',
          notifications_enabled: settings.notifications_enabled === undefined ? true : Boolean(settings.notifications_enabled),
          language: settings.language || localStorage.getItem('language') || 'English',
        };
        setForm(loadedForm);
        applyTheme(loadedForm.theme);
        applySelectedLanguage(loadedForm.language);
      } catch (err) {
        setError('Failed to load settings.');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const updateField = (event) => {
    const { name, value, type, checked } = event.target;
    const newValue = type === 'checkbox' ? checked : value;
    const updatedForm = { ...form, [name]: newValue };
    setForm(updatedForm);
    if (name === 'theme') applyTheme(newValue);
    if (name === 'language') applySelectedLanguage(newValue);
  };

  const saveSettings = async (event) => {
    event.preventDefault();
    setMessage('');
    setError('');
    try {
      await api.put('/settings', form);
      applyTheme(form.theme);
      applySelectedLanguage(form.language);
      setMessage('Settings updated successfully.');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to update settings.');
    }
  };

  if (loading) return <div className="loading">Loading settings...</div>;

  return (
    <main className="page-wrap">
      <header className="page-header">
        <div>
          <h1>Application Settings</h1>
          <p>Manage theme, API key settings, notifications, and language.</p>
        </div>
        <Link className="link-button" to="/dashboard">Back to Dashboard</Link>
      </header>

      {message && <div className="message success">{message}</div>}
      {error && <div className="message error">{error}</div>}

      <form className="card form-card settings-form" onSubmit={saveSettings}>
        <label>Theme Settings</label>
        <select name="theme" value={form.theme} onChange={updateField}>
          <option value="Light">Light</option>
          <option value="Dark">Dark</option>
          <option value="System">System</option>
        </select>

        <label>API Key Settings</label>
        <select name="api_provider" value={form.api_provider} onChange={updateField}>
          <option value="Gemini">Gemini</option>
          <option value="OpenAI">OpenAI</option>
          <option value="Fallback AI">Fallback AI</option>
        </select>

        <input
          name="api_key_label"
          value={form.api_key_label}
          onChange={updateField}
          placeholder="API key note"
        />

        <label className="checkbox-row">
          <input
            type="checkbox"
            name="notifications_enabled"
            checked={form.notifications_enabled}
            onChange={updateField}
          />
          Enable Notifications
        </label>

        <label>Language Settings</label>
        <select name="language" value={form.language} onChange={updateField}>
          <option value="English">English</option>
          <option value="Urdu">Urdu</option>
        </select>

        <button type="submit">Save Settings</button>
      </form>
    </main>
  );
}
