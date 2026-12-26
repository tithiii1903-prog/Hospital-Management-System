# Hospital Management System

A full-stack Hospital Management System with role-based dashboards for **Admin**, **Doctor**, and **Patient**, asynchronous background jobs with **Celery + Redis**, and automated email reminders and reports.

## Live Demo

- **Frontend (Vercel):** https://frontend-mghy.vercel.app/

## Default Admin Credentials

| Role  | Email       | Password |
| ----- | ----------- | -------- |
| Admin | `admin@123` | `admin`  |

*(Created automatically on startup in `Backend/app.py`.)*

---

## Tech Stack

- **Frontend:** Vue 3 (`vue3-sfc-loader`), Vuex, Vue Router, Bootstrap 5 (hosted on **Vercel**)
- **Backend:** Flask, Flask-RESTful, Flask-Security-Too, Flask-SQLAlchemy, Flask-Caching, Flask-Mail, Gunicorn (hosted on **Render**)
- **Database:** PostgreSQL (**Supabase** in production, SQLite locally)
- **Task Queue & Cache:** Celery Worker + Celery Beat + Redis (**Upstash** in production)

---

## Features

- **Admin:** Manage departments, doctors, patients, appointments, and search across records.
- **Doctor:** View dashboard, manage availability, view assigned patients and their medical history, and record treatments.
- **Patient:** Register/login, search doctors, book/manage appointments, view treatment history, and export medical history to CSV.
- **Background Jobs (Celery + Beat):**
  - Daily appointment reminders (`tasks.send_daily_reminders`)
  - Monthly doctor reports (`tasks.send_monthly_reports`)
  - Asynchronous CSV export

---

## Project Structure

```text
Hospital_management_24F2000636/
├── Backend/
│   ├── app.py               # Flask app factory, CORS, API routes, default admin seed
│   ├── authentication.py    # Login, Logout, Register endpoints
│   ├── config.py            # Environment-based app, DB, Redis, Celery & Mail config
│   ├── crud.py              # RESTful APIs for Admin, Doctor, Patient
│   ├── database.py          # SQLAlchemy instance
│   ├── extensions.py        # SafeCache & Flask-Mail
│   ├── model.py             # Database models
│   ├── tasks.py             # Celery background & scheduled tasks
│   ├── routes/
│   │   └── celery_config.py # Celery factory & Beat schedule
│   ├── requirements.txt
│   └── start.sh             # Render startup script (Celery Worker, Beat & Gunicorn)
├── Frontend/
│   ├── index.html
│   ├── main.js              # API client & Vue app mount
│   ├── router.js            # Client-side routes
│   ├── store.js             # Vuex state management
│   ├── views/               # Vue SFC views
│   └── vercel.json          # Vercel static deployment config
└── .gitignore
```

---

## Running Locally

### Prerequisites
- Python 3.10+
- Redis running on `127.0.0.1:6379`
- Node.js (for running the local Vite dev server)

### 1. Backend & Celery

```bash
cd Backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Start the Flask server, Celery worker, and Celery beat in separate terminals (from `Backend/`):

```bash
python app.py
```

```bash
celery -A app.celery worker --loglevel=info --pool=solo
```

```bash
celery -A app.celery beat --loglevel=info
```

### 2. Frontend

```bash
cd Frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.
