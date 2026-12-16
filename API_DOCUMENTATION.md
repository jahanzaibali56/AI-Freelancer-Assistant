# AI Freelancer Assistant API Documentation

Base URL: `http://localhost:5000/api`

All protected routes require:

```http
Authorization: Bearer <JWT_TOKEN>
```

## Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register user |
| POST | `/auth/login` | Login user |
| POST | `/auth/forgot-password` | Email a password reset link when email delivery is configured |
| POST | `/auth/reset-password` | Reset password |
| GET | `/auth/me` | Get logged-in user |

## Dashboard

| Method | Endpoint | Description |
|---|---|---|
| GET | `/dashboard/stats` | Dashboard widgets and recent activities |

## Profile

| Method | Endpoint | Description |
|---|---|---|
| GET | `/profile` | Get profile |
| PUT | `/profile` | Update profile |
| PUT | `/profile/change-password` | Change password |

## Settings

| Method | Endpoint | Description |
|---|---|---|
| GET | `/settings` | Get application settings |
| PUT | `/settings` | Update theme, API provider, notifications, and language |

## History

| Method | Endpoint | Description |
|---|---|---|
| GET | `/history` | Get proposal, cover letter, invoice, contract, gig, pricing, and reply history |

## Proposals

| Method | Endpoint | Description |
|---|---|---|
| POST | `/proposals/generate` | Generate proposal |
| GET | `/proposals` | Proposal history |
| PUT | `/proposals/:id` | Edit proposal |
| DELETE | `/proposals/:id` | Delete proposal |
| POST | `/proposals/:id/regenerate` | Regenerate proposal |
| GET | `/proposals/:id/export-pdf` | Download PDF |

## Cover Letters

| Method | Endpoint | Description |
|---|---|---|
| POST | `/cover-letters/generate` | Generate cover letter |
| GET | `/cover-letters` | Cover letter history |
| DELETE | `/cover-letters/:id` | Delete cover letter |

## Gigs and Pricing

| Method | Endpoint | Description |
|---|---|---|
| POST | `/gigs/generate` | Generate gig description |
| GET | `/gigs` | Gig history |
| DELETE | `/gigs/:id` | Delete gig |
| POST | `/pricing/calculate` | Smart pricing calculator |
| GET | `/pricing` | Pricing history |

## Client Documents

| Method | Endpoint | Description |
|---|---|---|
| POST | `/client-replies/generate` | Generate client reply |
| GET | `/client-replies` | Reply history |
| DELETE | `/client-replies/:id` | Delete reply |
| POST | `/invoices/generate` | Generate invoice |
| GET | `/invoices` | Invoice history |
| GET | `/invoices/:id/export-pdf` | Download invoice PDF |
| POST | `/contracts/generate` | Generate contract |
| GET | `/contracts` | Contract history |
| GET | `/contracts/:id/export-pdf` | Download contract PDF |
