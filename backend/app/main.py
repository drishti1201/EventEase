import os
from fastapi import FastAPI
from . import auth, bookings, events
from .db import init_db

def create_app(db_path=None):
    app = FastAPI(title="Event Ticket Booking")
    app.state.db_path = db_path or os.getenv("DB_PATH", "events.db")
    init_db(app.state.db_path)
    for module in (auth, events, bookings):
        app.include_router(module.router)
    return app
