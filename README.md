# EventSphere — Event Ticket Booking System

A full-stack assessment starter implementing event discovery, JWT authentication, event administration, ticket booking, booking history, and cancellation.

## Stack
- Frontend: React + Vite
- Backend: FastAPI + SQLAlchemy
- Database: SQLite (persistent local database file: `backend/eventsphere.db`)
- Authentication: JWT bearer tokens
- Tests: pytest

## Run locally (Windows PowerShell)

### 1. Backend
```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:EVENTSPHERE_SECRET="replace-with-a-long-random-secret"
$env:ADMIN_EMAIL="admin@example.com"
$env:ADMIN_PASSWORD="ChangeMe123!"
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

On startup, the configured admin account is created if it does not exist. Change the example credentials immediately.

### 2. Frontend (new terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open the Vite URL (normally http://localhost:5173).

## Included functionality
- User registration and login
- Password hashing and JWT authentication
- Admin bootstrap using environment variables
- Create, update, delete events (admin only)
- List upcoming events and search/filter by name, venue, category, date and price
- Book one or more tickets with seat availability validation
- My bookings
- Cancel own booking before event start; restore seats
- Admin add-seats endpoint
- SQLite persistence
- Basic backend tests

## Database
SQLite is used to make local setup fast. The database file is created automatically at first backend startup. It is not an in-memory database. For a production deployment, use PostgreSQL and configure an appropriate `DATABASE_URL`.

## Tests
From `backend` with the virtual environment active:
```powershell
pytest -q
```

## Important assessment work still required
This is a functional baseline, not a claim of a complete production-grade assessment. Before submitting:
1. Run the app and execute the tests.
2. Add more tests, especially authorization, cancellation edge cases, search filters and concurrent last-seat booking.
3. Review transaction/locking behavior for the selected database and document limitations.
4. Add screenshots and a detailed `My AI Usage` section.
5. Save your actual AI chat export in `prompts/` (do not fabricate it).
6. Add meaningful commits and ensure AI-assisted commits include the required co-author trailer.
7. Review the assessment PDF and verify every requirement.

## AI Usage
Add your own accurate account of AI tools used, what you accepted/changed, how you verified the output, and what you learned. Do not claim work or testing you have not performed.
