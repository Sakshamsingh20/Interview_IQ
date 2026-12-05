# InterviewIQ — AI Resume Analyzer, ATS Checker & Voice Interview Assistant

[![Deploy Interview_IQ Frontend to Pages](https://github.com/Sakshamsingh20/Interview_IQ/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/Sakshamsingh20/Interview_IQ/actions/workflows/deploy-pages.yml)
[![Live Full-Stack App](https://img.shields.io/badge/Live%20Full--Stack%20App-Render-10b981)](https://interview-iq-api-yu53.onrender.com)
[![Live Frontend](https://img.shields.io/badge/Live%20Frontend-GitHub%20Pages-2563eb)](https://sakshamsingh20.github.io/Interview_IQ/)

**InterviewIQ** is a full-stack AI career & interview preparation platform built with **React + Vite + Tailwind CSS (Mirror Glass UI)** and **FastAPI**, powered by **Gemini AI** and **Whisper** for live multi-factor ATS scoring, JD keyword matching, interactive AI chat, and voice mock interviews.

- **Live Full-Stack App (UI + Backend API):** https://interview-iq-api-yu53.onrender.com
- **Live Frontend Mirror (GitHub Pages):** https://sakshamsingh20.github.io/Interview_IQ/

## Architecture & Execution Flow

1. **Authentication & User Management (`app/routes/auth.py`, `app/routes/user.py`, `app/core/security.py`):** JWT-based user registration, login, and profile management backed by SQLAlchemy (`app/db/`).
2. **Resume & ATS Engine (`app/routes/resume.py`, `app/core/ai_engine.py`):** Parses uploaded resumes, evaluates ATS compatibility, and generates tailored career improvement insights.
3. **AI Chat & Voice Interview (`app/routes/chat.py`, `app/routes/voice_ai.py`):** Supports real-time text chat and Whisper-transcribed voice interview practice with AI feedback.
4. **Interactive Frontend (`frontend/`):** React 19 + Vite + Framer Motion + Tailwind CSS UI featuring `VoiceResumeChat.jsx` and modular page views (`frontend/pages/`, `frontend/services/`).

## Repository Structure

```text
Interview_IQ/
├── .github/workflows/deploy-pages.yml
├── README.md
├── requirements.txt
├── app/
│   ├── main.py
│   ├── core/          # ai_engine.py, config.py, security.py
│   ├── db/            # base.py, database.py
│   ├── models/        # user.py
│   ├── routes/        # auth.py, user.py, resume.py, chat.py, voice_ai.py
│   └── schemas/       # user.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── pages/
    ├── services/
    └── src/
        ├── App.jsx
        └── components/VoiceResumeChat.jsx
```

## Run Locally

### 1. Backend (FastAPI)

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# Swagger UI available at http://localhost:8000/docs
```

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

*(Note: GitHub Pages hosts the static React frontend; run the FastAPI server locally or on a Python host like Render/Railway for live API endpoints.)*
