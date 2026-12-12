# Event Ticket Booking System
FastAPI + SQLite REST API with JWT auth, admin event management, search, booking and cancellation.

A React and Tailwind single-page app sits on top of the API.

Author: Drishti Yadav

## Run the backend
    cd backend
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    JWT_SECRET=$(openssl rand -hex 32) uvicorn app.main:create_app --factory --reload

API docs: http://localhost:8000/docs

To make a registered user an admin:

    python -c "from app.db import make_admin; make_admin('events.db', 'you@example.com')"

## Run the frontend
Needs a current Node.js LTS. Keep the backend running, then in a second terminal:

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173. After being made an admin, log out and log in again.

## Screenshots
![Login](docs/login.png)
![Events (admin view)](docs/events.png)
![My Bookings](docs/bookings.png)

## Tests
    cd backend && python -m pytest --cov=app
    cd frontend && npm test

Results are in [test-report.txt](test-report.txt).

## Design decisions
- List and search return upcoming events only; search dates are UTC and inclusive.
- Events with bookings cannot be deleted, so booking records are preserved.
- Seat changes are conditional updates inside a transaction, to prevent overselling.

## My AI Usage
- **Tool:** Claude (Anthropic).
- **How:** Claude chose the stack and wrote the backend and frontend code, tests, commit messages, screenshots and this README draft from the assessment PDF.
- **My reflection:** _To be written by me: what I reviewed, changed and learned._
