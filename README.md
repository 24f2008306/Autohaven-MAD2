# AutoHaven - Vehicle Parking Management System

AutoHaven is a full-stack web application for managing vehicle parking. It allows users to book parking spots, view history, and receive notifications. Administrators can manage parking lots, spots, and view analytics.

## Tech Stack

- **Backend**: Python, Flask, SQLAlchemy, Celery, Redis
- **Frontend**: Vue.js 3, Vite, Bootstrap
- **Database**: SQLite (default)
- **Task Queue**: Celery with Redis
- **Caching**: Redis

## Prerequisites

Ensure you have the following installed:
- [Python 3.8+](https://www.python.org/)
- [Node.js & npm](https://nodejs.org/)
- [Redis](https://redis.io/) (Must be running for Celery and Caching)
- [MailHog](https://github.com/mailhog/MailHog) (Optional, for testing emails locally)

## Setup & Running

### 1. Start Redis
Make sure your Redis server is running on the default port `6379`.
```bash
redis-server
```

### 2. Backend Setup

Navigate to the `backend` directory:
```bash
cd backend
```

Create a virtual environment (recommended):
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Set up environment variables:
Copy `.env.example` to `.env` (if not already done) and adjust settings if needed.
```bash
cp .env.example .env
```

**Run the Celery Worker:**
Open a new terminal in `backend` and run:
```bash
# Windows
celery -A celery_worker.celery_app worker --loglevel=info --pool=solo

# Linux/Mac
celery -A celery_worker.celery_app worker --loglevel=info
```

**Run the Flask Application:**
In your main terminal (backend folder):
```bash
python app.py
```
The backend will run at `http://127.0.0.1:5000`.

> **Note:** A default admin account is created automatically on first run:
> - **Username**: `admin`
> - **Password**: `adminpass`

### 3. Frontend Setup

Navigate to the `frontend/frontend` directory:
```bash
cd ../frontend/frontend
```

Install dependencies:
```bash
npm install
```

Run the development server:
```bash
npm run dev
```
The frontend will run at `http://localhost:5173`.

## Features

- **User**: Register/Login, View Dashboard, Book Parking Spot, View Booking History, Export History to CSV, Receive Email Reminders.
- **Admin**: Dashboard with Analytics, Manage Parking Lots (Add/Edit/Delete), Manage Spots, View All Users, View All Reservations.
- **Background Jobs**:
  - Daily Reminder for users who haven't booked.
  - Monthly Activity Report via Email.
  - CSV Export of user history.

## Email Testing
The application is configured to use a local SMTP server (like MailHog) on port `1025` by default. If you don't have MailHog, you can change the SMTP settings in `backend/.env` or `backend/config.py`.
