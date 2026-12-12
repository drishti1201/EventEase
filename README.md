# EventEase – Event Ticket Booking System

A full-stack Event Ticket Booking System built using FastAPI, SQLite, React and Tailwind CSS.

## Features
- User registration and login with JWT authentication.
- Event browsing and search.
- Event booking and cancellation.
- Admin event management.
- Seat availability management.
- REST API with SQLite database.

## Tech Stack
- **Backend:** Python, FastAPI, SQLite
- **Frontend:** React, Tailwind CSS
- **Authentication:** JWT
- **Testing:** Pytest

## Project Structure

The project source code is available in two ZIP archives:

- `backend.zip` – Backend source code.
- `frontend.zip` – Frontend source code.

Extract both ZIP files before running the application.

## Run the Backend

```bash
cd backend
python -m venv .venv
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:create_app --factory --reload
```

API documentation:

http://localhost:8000/docs

## Run the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the application:

http://localhost:5173

## Tests

Backend tests:

```bash
cd backend
python -m pytest --cov=app
```

Frontend tests:

```bash
cd frontend
npm test
```

## Design Decisions

- Only upcoming events are displayed in event listings.
- Events with existing bookings cannot be deleted.
- Seat availability is updated using database transactions to prevent overselling.
- Booking records are preserved.

## My AI Usage

- **Tool:** Claude (Anthropic).
- **How:** Used AI assistance during development for architecture, backend and frontend implementation, testing and documentation.
- **My Reflection:** To be completed based on my own review, modifications and learning.

## Author

**Drishti Yadav**

GitHub: https://github.com/drishti1201
