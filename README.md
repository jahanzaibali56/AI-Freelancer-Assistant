# AI Freelancer Assistant

AI Freelancer Assistant is a full-stack AI-powered web application that helps freelancers automate daily workflow tasks such as writing proposals, cover letters, gig descriptions, client replies, invoices, contracts, and pricing suggestions.

---

## Features

### Authentication

- User registration
- User login
- Forgot password and reset password
- JWT session management
- Password hashing with bcrypt

### Dashboard

- Total generated proposals
- Cover letters created
- Active clients
- Gig descriptions
- Pricing calculations
- Total invoices
- Contracts
- Client replies
- AI credits
- Recent activities
- Quick actions

### AI Tools

- Proposal generator
- Cover letter generator
- Gig description generator
- Smart pricing calculator
- Client reply generator
- Contract generator
- Groq API integration with built-in templates as a fallback
- Fallback AI response handling for quota/API errors

### Business Documents

- Invoice generator
- Contract generator
- PDF download/export functionality

### History Module

- Proposal history
- Cover letter history
- Invoice history
- Contract history
- Gig history
- Pricing history
- Client reply history

### User Profile

- Edit profile
- Profile picture URL
- Skills and bio
- Change password
- Account settings

### Application Settings

- Theme settings
- API provider settings
- API key label/settings
- Notification settings
- Language settings

---

## Tech Stack

### Frontend

- React
- Vite
- React Router DOM
- Axios
- Lucide React
- CSS3

### Backend

- Flask
- Flask-CORS
- Flask-JWT-Extended
- Flask-Bcrypt
- MySQL Connector
- Python Dotenv
- ReportLab
- Google GenAI SDK

### Database

- MySQL

---

## Project Structure

```text
AI-Freelancer-Assistant/
├── backend/
│   ├── app.py
│   ├── ai_service.py
│   ├── config.py
│   ├── db.py
│   ├── extensions.py
│   ├── pdf_utils.py
│   ├── requirements.txt
│   └── routes/
├── frontend/
│   ├── index.html
│   ├── package.json
│   └── src/
├── database/
│   ├── schema.sql
├── API_DOCUMENTATION.md
├── PROJECT_DOCUMENTATION.md
└── README.md
```

---

## Backend Setup

```bash
cd backend
cp .env.example .env
python3 -m pip install -r requirements.txt
python3 app.py
```

Backend runs on:

```text
http://localhost:5000
```

---

## Frontend Setup

```bash
cd frontend
npm ci
npm run dev
```

Frontend runs on:

```text
http://localhost:5173
```

---

## Environment Variables

Use `backend/.env.example` for local MySQL credentials and optional Groq and email
settings. Vite defaults to `http://localhost:5000/api` during development. Set
`VITE_API_URL` in `frontend/.env` to use a different API.

---

## Database Setup

Import this file in MySQL:

```text
database/schema.sql
```

Or run backend once. The backend automatically creates required tables using `init_db()`.

---

## API Documentation

See:

```text
API_DOCUMENTATION.md
```

---

## Project Documentation

See:

```text
PROJECT_DOCUMENTATION.md
```

---

## Deployment from GitHub

Link the same GitHub repository and production branch in Railway and Vercel.

| Service | Setting | Value |
| --- | --- | --- |
| Railway API | Root directory | `/backend` |
| Railway API | Start command | `gunicorn app:app` |
| Railway API | Health check path | `/api/health` |
| Railway API | MySQL connection | `MYSQL_URL=${{MySQL.MYSQL_URL}}` using your MySQL service name, or the existing `DB_*` settings |
| Railway API | Secrets | `SECRET_KEY` and `JWT_SECRET_KEY`, each generated separately |
| Vercel frontend | Root directory and framework | `frontend`, Vite |
| Vercel frontend | `VITE_API_URL` | Public HTTPS URL of the Railway API, for example `https://your-api.up.railway.app/api` |

The API initializes tables inside the selected MySQL database on startup.
Check the Railway domain’s `/api/health` for a 200 response before testing registration.
Vercel reads `VITE_API_URL` at build time. Redeploy after updating it and open
`/register` directly to check the SPA rewrite.

Optionally set `FRONTEND_ORIGIN` to the Vercel origin to restrict CORS to that
frontend. To enable password-reset email, also set `RESEND_API_KEY` and
`RESET_EMAIL_FROM` to a sender on a verified Resend domain.
