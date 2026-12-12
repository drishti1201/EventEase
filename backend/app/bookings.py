"""Booking and cancellation rules. Each change runs in a single transaction."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StrictInt
from .events import find_event, utc_iso
from .security import current_user, get_db

router = APIRouter(prefix="/api")
SELECT = ("SELECT b.*, e.name AS event_name, e.starts_at FROM bookings b "
          "JOIN events e ON e.id = b.event_id ")

class Tickets(BaseModel):
    tickets: StrictInt = Field(ge=1)

def find_booking(db, booking_id):
    row = db.execute(SELECT + "WHERE b.id = ?", (booking_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Booking not found")
    return dict(row)

@router.post("/events/{event_id}/book", status_code=201)
def book(event_id: int, body: Tickets, user=Depends(current_user), db=Depends(get_db)):
    event = find_event(db, event_id)
    if body.tickets > event["seats"]:
        raise HTTPException(409, "Not enough seats available")
    with db:
        # The conditions are re-checked inside the write to prevent overselling.
        taken = db.execute(
            "UPDATE events SET seats = seats - ? WHERE id = ? AND seats >= ? AND starts_at > ?",
            (body.tickets, event_id, body.tickets, utc_iso()))
        if not taken.rowcount:
            raise HTTPException(409, "Event has started or seats are no longer available")
        cur = db.execute(
            "INSERT INTO bookings(user_id,event_id,tickets,total_price,booked_at) "
            "SELECT ?, id, ?, round(price * ?, 2), ? FROM events WHERE id = ?",
            (user["id"], body.tickets, body.tickets, utc_iso(), event_id))
    return find_booking(db, cur.lastrowid)

@router.get("/bookings/me")
def my_bookings(user=Depends(current_user), db=Depends(get_db)):
    rows = db.execute(SELECT + "WHERE b.user_id = ? ORDER BY b.id DESC", (user["id"],))
    return [dict(r) for r in rows]

@router.post("/bookings/{booking_id}/cancel")
def cancel(booking_id: int, user=Depends(current_user), db=Depends(get_db)):
    booking = find_booking(db, booking_id)
    if booking["user_id"] != user["id"]:
        raise HTTPException(403, "You can only cancel your own bookings")
    if booking["starts_at"] <= utc_iso():
        raise HTTPException(409, "Event has already started")
    with db:
        changed = db.execute("UPDATE bookings SET status = 'cancelled' "
                             "WHERE id = ? AND status = 'confirmed'", (booking_id,))
        if not changed.rowcount:
            raise HTTPException(409, "Booking is already cancelled")
        db.execute("UPDATE events SET seats = seats + ? WHERE id = ?",
                   (booking["tickets"], booking["event_id"]))
    return find_booking(db, booking_id)
