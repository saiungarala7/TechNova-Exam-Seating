# TechNova – Smart Examination Seating Management System

This package preserves the supplied TechNova HTML/CSS interface and connects it to a Python Flask API and MySQL database. The frontend is served by Flask so browser requests use the same origin.

## Included
- Existing `index.html` and `styles.css` design retained.
- Vanilla JavaScript updated to retrieve and mutate records through Flask APIs (no localStorage persistence).
- MySQL-backed student, examination, hall and seat allocation records.
- Python sequential seat allocation with capacity checks and transaction handling.
- Individual hall PDF and complete all-halls PDF using ReportLab.
- CSV export and student roll-number allocation lookup.
- Seed data for local demonstration.

## Requirements
- Windows 10/11
- Python 3.10+
- MySQL Server running locally

## Setup (Windows CMD)
1. Extract the ZIP.
2. Create a MySQL database/user, or use an existing MySQL root account.
3. Open the project folder in VS Code.
4. Run `run.bat` once to create `.venv`, install packages and create `.env.example` copy.
5. Edit `.env` and set `DATABASE_URL`, for example:

   `DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/technova_exam_db?charset=utf8mb4`

   Set a private `FLASK_SECRET_KEY` and `INSTITUTION_NAME` too.
6. Create the database in MySQL Workbench:

   `CREATE DATABASE technova_exam_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`

7. Initialize tables and demo data:

   `python database\seed_data.py`

8. Start the app:

   `python app.py`

9. Open `http://127.0.0.1:5000`.
10. Check `http://127.0.0.1:5000/api/health` for MySQL connectivity.

## Demo data
- Admin account is seeded: `admin` / `TechNova@123` (local demo only). The existing interface now displays a sign-in gate and protects admin API routes with a Flask session.
- 15 students, 3 examinations and 3 halls are seeded.
- The current frontend exposes the admin workspace directly. The authentication API exists, but the login screen and strict authorization middleware are not yet wired into this supplied UI; do not expose this development build publicly until that is completed.

## API endpoints
- `GET/POST /api/students`
- `PUT/DELETE /api/students/<roll_number>`
- `GET/POST /api/exams`
- `PUT/DELETE /api/exams/<exam_id>`
- `GET/POST /api/halls`
- `PUT/DELETE /api/halls/<hall_id>`
- `GET /api/allocations?exam_id=...&hall_id=...`
- `POST /api/allocations`
- `GET /api/dashboard`
- `GET /api/students/<roll_number>/allocation`
- `GET /api/reports/exams/<exam_id>/halls/<hall_id>/pdf`
- `GET /api/reports/exams/<exam_id>/all-halls/pdf`
- `GET /api/reports/exams/<exam_id>/csv`
- `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`

## Notes / current implementation limits
- The frontend design is retained; its JavaScript data layer now calls Flask APIs.
- Allocation currently selects all students or a selected department and assigns in roll-number order across halls. Although the eligibility table is created and seeded, the allocation endpoint currently uses the student directory as the source; exam-specific eligibility management should be added before institutional use.
- Student lookup by roll number is suitable only for a controlled local expo demo. Add student authentication or a protected lookup token before public deployment.
- Admin APIs require a logged-in Flask session. Set a strong secret key and use HTTPS before any deployment.
- Automated end-to-end testing against your own MySQL instance remains to be run after you configure your local credentials. Do not treat the project as production-secure until the above items are addressed.
