import React, { useEffect } from "react";
import { Navigate, Route, Routes } from 'react-router-dom';
import Login from './pages/Login.jsx';
import Register from './pages/Register.jsx';
import ForgotPassword from './pages/ForgotPassword.jsx';
import Dashboard from './pages/Dashboard.jsx';
import ProposalGenerator from './pages/ProposalGenerator.jsx';
import CoverLetterGenerator from './pages/CoverLetterGenerator.jsx';
import GigDescriptionGenerator from './pages/GigDescriptionGenerator.jsx';
import PricingCalculator from './pages/PricingCalculator.jsx';
import ClientReplyGenerator from './pages/ClientReplyGenerator.jsx';
import InvoiceGenerator from './pages/InvoiceGenerator.jsx';
import ContractGenerator from './pages/ContractGenerator.jsx';
import History from './pages/History.jsx';
import Profile from './pages/Profile.jsx';
import Settings from './pages/Settings.jsx';
import { initLanguageObserver, applyLanguage } from './i18n.js';

function ProtectedRoute({ children }) {
  const token = localStorage.getItem('token');
  return token ? children : <Navigate to="/login" replace />;
}

export default function App() {
  useEffect(() => {
    initLanguageObserver();
  }, []);

  useEffect(() => {
    setTimeout(() => applyLanguage(), 80);
  });

  return (
    <Routes>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/proposals" element={<ProtectedRoute><ProposalGenerator /></ProtectedRoute>} />
      <Route path="/cover-letters" element={<ProtectedRoute><CoverLetterGenerator /></ProtectedRoute>} />
      <Route path="/gigs" element={<ProtectedRoute><GigDescriptionGenerator /></ProtectedRoute>} />
      <Route path="/pricing" element={<ProtectedRoute><PricingCalculator /></ProtectedRoute>} />
      <Route path="/client-replies" element={<ProtectedRoute><ClientReplyGenerator /></ProtectedRoute>} />
      <Route path="/invoices" element={<ProtectedRoute><InvoiceGenerator /></ProtectedRoute>} />
      <Route path="/contracts" element={<ProtectedRoute><ContractGenerator /></ProtectedRoute>} />
      <Route path="/history" element={<ProtectedRoute><History /></ProtectedRoute>} />
      <Route path="/profile" element={<ProtectedRoute><Profile /></ProtectedRoute>} />
      <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />
    </Routes>
  );
}
