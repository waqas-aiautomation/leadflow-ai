# LeadFlow AI – Intelligent Lead Qualification & CRM

An AI-powered lead qualification and management platform that helps businesses analyze incoming leads, identify potential customers, manage sales activities, and automate personalized follow-up emails.

## Project Overview

LeadFlow AI combines Google's Gemini AI, Python, FastAPI, SQLite, and n8n to create an intelligent lead management workflow.

The platform analyzes customer inquiries, calculates lead scores, categorizes leads, and provides an admin dashboard to manage the complete lead lifecycle.

## Key Features

- **AI Lead Qualification:** Uses Google Gemini AI to analyze customer requirements and buying intent.
- **Automated Lead Scoring:** Assigns scores from 0–100.
- **Lead Classification:** Categorizes leads as Hot, Warm, or Cold.
- **Admin Dashboard:** Displays leads, statistics, and customer information.
- **Lead Management:** Search leads, view details, and update lead statuses.
- **Internal Notes:** Save administrative notes for individual leads.
- **Activity History:** Tracks important actions performed on each lead.
- **AI Follow-up Generation:** Creates personalized follow-up messages.
- **Email Automation:** Uses n8n and Gmail to send automated notifications and follow-up emails.
- **Admin Authentication:** Protects administrative API endpoints with bearer-token authentication.

## Application Screenshots

### 1. Customer Homepage
![Customer Homepage](screenshots/homepage.png)

### 2. Lead Submission Form
![Lead Submission Form](screenshots/lead-form.png)

### 3. Admin Dashboard
![Admin Dashboard](screenshots/dashboard.png)

### 4. Lead Details
![Lead Details](screenshots/lead-details.png)

### 5. Activity History
![Activity History](screenshots/activity-history.png)

### 6. AI Lead Analysis
![AI Analysis](screenshots/ai-analysis.png)

### 7. AI Follow-up Email
![Follow-up Email](screenshots/follow-up-email.png)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API |
| Google Gemini AI | AI-powered lead analysis |
| SQLite | Database |
| HTML5 | Frontend structure |
| CSS3 | User interface styling |
| JavaScript | Frontend functionality |
| n8n | Workflow automation |
| Gmail | Email notifications |
| Git & GitHub | Version control |

## System Architecture

```text
Customer Website
       |
       v
  FastAPI Backend
       |
       v
   Gemini AI
       |
       v
 Lead Scoring System
       |
       v
   SQLite Database
       |
       v
 Admin Dashboard
       |
       v
 Follow-up Generation
       |
       v
   n8n Automation
       |
       v
       Gmail
```

## Project Structure

```text
AI-Lead-Qualification-Agent/
│
├── frontend/
│   ├── index.html
│   ├── admin-login.html
│   ├── dashboard.html
│   ├── lead-details.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── app.js
│       ├── dashboard.js
│       ├── leads.js
│       └── login.js
│
├── python/
│   ├── api.py
│   ├── ai_engine.py
│   ├── auth.py
│   ├── config.py
│   ├── database.py
│   ├── lead_scoring.py
│   ├── main.py
│   └── schemas.py
│
├── n8n workflow/
│   └── lead_followup.json
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/waqas-aiautomation/leadflow-ai.git
```

### 2. Open the Project

```bash
cd leadflow-ai
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root.

Configure the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key

DEBUG=False

N8N_WEBHOOK_URL=your_n8n_lead_webhook_url

N8N_SEND_EMAIL_WEBHOOK_URL=your_n8n_email_webhook_url

ADMIN_USERNAME=your_admin_username

ADMIN_PASSWORD_HASH=your_generated_password_hash

ADMIN_TOKEN_SECRET=your_generated_secret

ADMIN_TOKEN_EXPIRE_MINUTES=60
```

**Important:** Never upload your actual API keys, passwords, authentication secrets, or `.env` file to GitHub.

### 6. Start the Backend

From the project root, run:

```bash
python -m uvicorn api:app --app-dir python --reload
```

Backend API:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 7. Start the Frontend

Open the `frontend` folder in VS Code and launch `index.html` using the Live Server extension.

The n8n workflows must also be configured separately for email automation.

## API Overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/leads` | Submit a new lead |
| POST | `/api/admin/login` | Admin login |
| GET | `/api/leads` | Retrieve leads |
| GET | `/api/leads/{lead_id}` | Retrieve lead details |
| GET | `/api/dashboard/stats` | Dashboard statistics |
| POST | `/api/leads/{lead_id}/generate-follow-up` | Generate AI follow-up |
| POST | `/api/leads/{lead_id}/send-follow-up` | Send follow-up email |
| PUT | `/api/leads/{lead_id}/status` | Update lead status |
| PUT | `/api/leads/{lead_id}/notes` | Save internal notes |
| GET | `/api/leads/{lead_id}/activities` | Retrieve activity history |

Administrative endpoints require authentication.

## Future Improvements

- Advanced sales analytics and reporting.
- Lead export to CSV and Excel.
- Role-based admin access.
- Cloud deployment.
- Improved automated sales workflows.
- Production-grade security enhancements.

## Project Status

**Core functionality implemented and locally tested.**

This is a portfolio project demonstrating practical AI integration, backend development, database management, frontend development, authentication, and workflow automation.

## Author

**Waqas AI Automation**

GitHub: https://github.com/waqas-aiautomation

---

*Built to demonstrate practical applications of AI-powered business automation.*