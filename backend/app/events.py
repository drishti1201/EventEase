"""Event management and search."""
import sqlite3
from datetime import date, datetime, timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import AwareDatetime, BaseModel, Field, StrictInt
from .security import admin_user, current_user, get_db

router = APIRouter(prefix="/api/events", dependencies=[Depends(current_user)])
ADMIN = [Depends(admin_user)]

class Event(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    venue: str = Field(min_length=1)
    category: Literal["concert", "conference", "sports", "theatre"]
    starts_at: AwareDatetime
    price: float = Field(ge=0, allow_inf_nan=False)
    seats: StrictInt = Field(ge=0)

    def row(self):
        data = self.model_dump()
        data["starts_at"] = utc_iso(self.starts_at)
        return data

class Seats(BaseModel):
    seats: StrictInt = Field(ge=1)

def utc_iso(moment=None):
    """Fixed-format UTC text, so string comparison matches time order."""
    moment = moment or datetime.now(timezone.utc)
    return moment.astimezone(timezone.utc).isoformat(timespec="seconds")

def find_event(db, event_id):
    row = db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Event not found")
    return dict(row)

def write(db, sql, values):
    try:
        with db:
            return db.execute(sql, values)
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Event code already exists")

@router.post("", status_code=201, dependencies=ADMIN)
def add_event(event: Event, db=Depends(get_db)):
    cur = write(db, "INSERT INTO events(code,name,venue,category,starts_at,price,seats) VALUES "
                "(:code,:name,:venue,:category,:starts_at,:price,:seats)", event.row())
    return find_event(db, cur.lastrowid)

@router.get("")
@router.get("/search")
def search(name: str = "", venue: str = "", category: str = "", date_from: date | None = None,
           date_to: date | None = None, min_price: float | None = None,
           max_price: float | None = None, db=Depends(get_db)):
    """Upcoming events matching every supplied filter. Dates are UTC and inclusive."""
    filters = [("starts_at > ?", utc_iso()),
               ("instr(lower(name), lower(?))", name),
               ("instr(lower(venue), lower(?))", venue),
               ("category = ?", category),
               ("substr(starts_at,1,10) >= ?", date_from and date_from.isoformat()),
               ("substr(starts_at,1,10) <= ?", date_to and date_to.isoformat()),
               ("price >= ?", min_price), ("price <= ?", max_price)]
    active = [(sql, v) for sql, v in filters if v not in ("", None)]
    where = " AND ".join(sql for sql, _ in active)
    rows = db.execute(f"SELECT * FROM events WHERE {where} ORDER BY starts_at",
                      [v for _, v in active])
    return [dict(r) for r in rows]

@router.put("/{event_id}", dependencies=ADMIN)
def update_event(event_id: int, event: Event, db=Depends(get_db)):
    find_event(db, event_id)
    write(db, "UPDATE events SET code=:code,name=:name,venue=:venue,category=:category,"
          "starts_at=:starts_at,price=:price,seats=:seats WHERE id=:id",
          {**event.row(), "id": event_id})
    return find_event(db, event_id)

@router.delete("/{event_id}", status_code=204, dependencies=ADMIN)
def delete_event(event_id: int, db=Depends(get_db)):
    find_event(db, event_id)
    try:
        with db:
            db.execute("DELETE FROM events WHERE id = ?", (event_id,))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Event has bookings and cannot be deleted")

@router.post("/{event_id}/add-seats", dependencies=ADMIN)
def add_seats(event_id: int, body: Seats, db=Depends(get_db)):
    find_event(db, event_id)
    with db:
        db.execute("UPDATE events SET seats = seats + ? WHERE id = ?", (body.seats, event_id))
    return find_event(db, event_id)
