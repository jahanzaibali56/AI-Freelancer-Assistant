import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api.js';

export default function Profile() {
  const [form, setForm] = useState({ name: '', profession: '', skills: '', experience_level: '', bio: '', profile_image: '' });
  const [passwords, setPasswords] = useState({ current_password: '', new_password: '' });
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const response = await api.get('/profile');
        const profile = response.data.profile || {};
        setForm({
          name: profile.name || '',
          profession: profile.profession || '',
          skills: profile.skills || '',
          experience_level: profile.experience_level || '',
          bio: profile.bio || '',
          profile_image: profile.profile_image || '',
        });
      } catch (err) {
        setError('Failed to load profile.');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const updateField = (event) => setForm({ ...form, [event.target.name]: event.target.value });
  const updatePasswordField = (event) => setPasswords({ ...passwords, [event.target.name]: event.target.value });

  const saveProfile = async (event) => {
    event.preventDefault();
    setMessage(''); setError('');
    try {
      const response = await api.put('/profile', form);
      localStorage.setItem('user', JSON.stringify(response.data.profile));
      setMessage('Profile updated successfully.');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to update profile.');
    }
  };

  const changePassword = async (event) => {
    event.preventDefault();
    setMessage(''); setError('');
    try {
      await api.put('/profile/change-password', passwords);
      setPasswords({ current_password: '', new_password: '' });
      setMessage('Password changed successfully.');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to change password.');
    }
  };

  if (loading) return <div className="loading">Loading profile...</div>;

  return (
    <main className="page-wrap">
      <header className="page-header">
        <div>
          <h1>User Profile</h1>
          <p>Edit profile, upload profile picture URL, and manage password.</p>
        </div>
        <Link className="link-button" to="/dashboard">Back to Dashboard</Link>
      </header>

      {message && <div className="message success">{message}</div>}
      {error && <div className="message error">{error}</div>}

      <section className="two-column">
        <form className="card form-card" onSubmit={saveProfile}>
          <h2>Edit Profile</h2>
          <input name="name" placeholder="Full Name" value={form.name} onChange={updateField} required />
          <input name="profession" placeholder="Profession" value={form.profession} onChange={updateField} />
          <input name="experience_level" placeholder="Experience Level" value={form.experience_level} onChange={updateField} />
          <textarea name="skills" placeholder="Skills" value={form.skills} onChange={updateField} />
          <textarea name="bio" placeholder="Bio" value={form.bio} onChange={updateField} />
          <input name="profile_image" placeholder="Profile Picture URL" value={form.profile_image} onChange={updateField} />
          <button type="submit">Save Profile</button>
        </form>

        <form className="card form-card" onSubmit={changePassword}>
          <h2>Change Password</h2>
          <input type="password" name="current_password" placeholder="Current Password" value={passwords.current_password} onChange={updatePasswordField} required />
          <input type="password" name="new_password" placeholder="New Password" value={passwords.new_password} onChange={updatePasswordField} required />
          <button type="submit">Change Password</button>
          <div className="preview-box">
            <h3>Account Settings</h3>
            <p>Keep your profile updated so AI-generated documents can sound more professional and personalized.</p>
          </div>
        </form>
      </section>
    </main>
  );
}
