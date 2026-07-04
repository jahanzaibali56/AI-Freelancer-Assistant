import React from "react";
import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Briefcase, Calculator, FileSignature, FileText, History, Mail, MessageSquare, Receipt, Settings, Sparkles, Store, UserCircle, Users } from 'lucide-react';
import api from '../api.js';

const widgetIcons = {
  total_generated_proposals: FileText,
  cover_letters_created: Mail,
  active_clients: Users,
  total_invoices: Receipt,
  ai_credits: Sparkles,
  gig_descriptions: Store,
  pricing_calculations: Calculator,
  contracts: FileSignature,
  client_replies: MessageSquare,
};

const widgetLabels = {
  total_generated_proposals: 'Total Generated Proposals',
  cover_letters_created: 'Cover Letters Created',
  active_clients: 'Active Clients',
  total_invoices: 'Total Invoices',
  ai_credits: 'AI Credits',
  gig_descriptions: 'Gig Descriptions',
  pricing_calculations: 'Pricing Calculations',
  contracts: 'Contracts',
  client_replies: 'Client Replies',
};

export default function Dashboard() {
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('user') || '{}'));

  useEffect(() => {
    async function loadDashboard() {
      try {
        const [statsResponse, userResponse] = await Promise.all([
          api.get('/dashboard/stats'),
          api.get('/auth/me'),
        ]);
        setData(statsResponse.data);
        setUser(userResponse.data.user);
      } catch (error) {
        localStorage.removeItem('token');
        navigate('/login');
      }
    }
    loadDashboard();
  }, [navigate]);

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    navigate('/login');
  };

  if (!data) {
    return <div className="loading">Loading dashboard...</div>;
  }

  return (
    <main className="dashboard">
      <aside className="sidebar">
        <div className="brand"><Briefcase /> AI Freelancer</div>
        <nav>
          <a className="active">Dashboard</a>
          <Link to="/proposals">Proposals</Link>
          <Link to="/cover-letters">Cover Letters</Link>
          <Link to="/gigs">Gig Descriptions</Link>
          <Link to="/pricing">Smart Pricing</Link>
          <Link to="/client-replies">Client Replies</Link>
          <Link to="/invoices">Invoices</Link>
          <Link to="/contracts">Contracts</Link>
          <Link to="/history">History</Link>
          <Link to="/profile">Profile</Link>
          <Link to="/settings">Settings</Link>
        </nav>
      </aside>

      <section className="content">
        <header className="topbar">
          <div>
            <h1>Dashboard</h1>
            <p>Welcome, {user?.name || 'Freelancer'} — manage your daily freelance workflow.</p>
          </div>
          <button className="logout" onClick={logout}>Logout</button>
        </header>

        <section className="widgets">
          {Object.entries(data.widgets).map(([key, value]) => {
            const Icon = widgetIcons[key] || FileText;
            return (
              <article className="widget" key={key}>
                <div className="widget-icon"><Icon size={24} /></div>
                <div>
                  <p>{widgetLabels[key]}</p>
                  <h2>{value}</h2>
                </div>
              </article>
            );
          })}
        </section>

        <section className="dashboard-grid">
          <article className="panel">
            <h2>Quick Actions</h2>
            <div className="quick-actions">
              <button onClick={() => navigate('/proposals')}>Generate Proposal</button>
              <button onClick={() => navigate('/cover-letters')}>Create Cover Letter</button>
              <button onClick={() => navigate('/gigs')}>Generate Gig Description</button>
              <button onClick={() => navigate('/pricing')}>Calculate Smart Pricing</button>
              <button onClick={() => navigate('/client-replies')}>Generate Client Reply</button>
              <button onClick={() => navigate('/invoices')}>Create Invoice</button>
              <button onClick={() => navigate('/contracts')}>Generate Contract</button>
              <button onClick={() => navigate('/history')}>View Full History</button>
              <button onClick={() => navigate('/profile')}>Edit Profile</button>
              <button onClick={() => navigate('/settings')}>App Settings</button>
            </div>
          </article>

          <article className="panel">
            <h2>Recent Activities</h2>
            <div className="activities">
              {data.recent_activities.length === 0 && <p>No activities yet.</p>}
              {data.recent_activities.map((activity, index) => (
                <div className="activity" key={index}>
                  <strong>{activity.activity_type}</strong>
                  <span>{activity.description}</span>
                </div>
              ))}
            </div>
          </article>
        </section>
      </section>
    </main>
  );
}
