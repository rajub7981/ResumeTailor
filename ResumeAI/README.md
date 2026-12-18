# ResumeAI: AI-powered resume tailoring and job description matching

React + Vite frontend, Django REST backend, **MySQL** database, optional Google Gemini AI.

## Pages (sidebar)
Dashboard (applications, resumes, analyses, average score) | Resume upload | Job description |
Resume analysis | ATS score | Missing skills | AI suggestions | Tailored resume (edit, PDF/Word) |
Resume download | History (status tracking) | Profile. Public pages: Home, Register, Login.

## Setup (Windows or Linux). Needs Python 3.11+, Node 20+, MySQL 8
1. **Database and backend**
   ```
   cd backend
   pip install -r requirements.txt
   copy .env.example .env        (Linux: cp .env.example .env)   then put your MySQL password in .env
   python create_database.py
   python manage.py migrate
   python manage.py runserver
   ```
2. **Frontend** (second terminal)
   ```
   cd frontend
   npm install
   npm run dev
   ```
   Open http://localhost:5173
3. **Gemini (optional)**: put a key from https://aistudio.google.com/apikey in `GEMINI_API_KEY` in `backend/.env`.
   Without a key, clearly labelled built-in rules produce the suggestions and tailored resume.

## Where login data is stored
MySQL database `resumeai`, table `USER`. Passwords are stored as PBKDF2 hashes, never as plain text.
Check with: `SELECT user_id, username, email, LEFT(password, 20) FROM USER;`
Tables follow the report's E-R diagram: USER, RESUME, JOB_DESCRIPTION, RESUME_ANALYSIS, AI_RECOMMENDATION.

## Tests and screenshots
- `cd backend && python manage.py test core` runs 10 tests against a temporary MySQL database.
- With both servers running: `python scripts/take_screenshots.py` re-creates the report figures in `docs/screenshots`.
- `python scripts/fill_report.py <original.pdf> <output.pdf>` inserts them into the report.
