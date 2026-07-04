# Project Documentation

## Project Overview

AI Freelancer Assistant is a complete AI-powered web application for freelancers. It helps users generate proposals, cover letters, gig descriptions, pricing estimates, client replies, invoices, and contracts.

## Main Modules

- Authentication system
- Responsive dashboard
- Proposal generator
- Cover letter generator
- Gig description generator
- Smart pricing calculator
- Client reply generator
- Invoice generator with PDF download
- Contract generator with PDF export
- Document history center
- User profile management
- Application settings

## Technology Stack

### Frontend

- React
- Vite
- React Router
- Axios
- Lucide React
- CSS3 responsive layout

### Backend

- Flask
- Flask-JWT-Extended
- Flask-Bcrypt
- Flask-CORS
- MySQL Connector
- ReportLab
- Google Gemini API through `google-genai`

### Database

- MySQL

## AI Integration

The backend uses Gemini API through `backend/ai_service.py`. The service includes fallback handling so the app continues working if the API key is missing or quota is exhausted.

## Security Improvements

- Password hashing with bcrypt
- JWT-based protected routes
- Environment variable configuration
- `.env` ignored from Git
- Form validation on frontend and backend
- API error handling and fallback messages

## Final Testing Checklist

- Register and login user
- Generate and save proposal
- Generate and save cover letter
- Generate gig description
- Calculate smart pricing
- Generate client reply
- Generate invoice and download PDF
- Generate contract and export PDF
- Edit profile
- Change password
- Update application settings
- View full history
- Test responsive layout on smaller screens
