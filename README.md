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
- Gemini API integration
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
│   └── ai_freelancer_assistant.sql
├── API_DOCUMENTATION.md
├── PROJECT_DOCUMENTATION.md
├── DEPLOYMENT_GUIDE.md
└── README.md
```

---

## Backend Setup

```bash
cd backend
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
npm install
npm run dev
```

Frontend runs on:

```text
http://localhost:5173
```

---

## Environment Variables

Create `backend/.env`:

```env
SECRET_KEY=change_this_secret_key
JWT_SECRET_KEY=change_this_jwt_secret_key
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=ai_freelancer_assistant
DB_PORT=3306
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.0-flash
```

---

## Database Setup

Import this file in MySQL:

```text
database/ai_freelancer_assistant.sql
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

## Deployment

See:

```text
DEPLOYMENT_GUIDE.md
```

---

## Final Deliverables Included

- Complete working AI Freelancer Assistant
- Responsive frontend UI
- Functional Flask backend
- MySQL database integration
- AI API integration
- CRUD operations
- Authentication system
- PDF download functionality
- Database file
- API documentation
- Project documentation
- Deployment guide
