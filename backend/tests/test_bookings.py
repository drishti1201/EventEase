import pytest
from conftest import EVENT, login

def make_event(client, admin, **changes):
    return client.post("/api/events", json={**EVENT, **changes}, headers=admin).json()["id"]

def book(client, headers, event, tickets):
    return client.post(f"/api/events/{event}/book", json={"tickets": tickets}, headers=headers)

def seats(client, headers):
    return client.get("/api/events", headers=headers).json()[0]["seats"]

def test_booking_stores_record_and_reduces_seats(client, admin, user):
    res = book(client, user, make_event(client, admin), 2)
    assert res.status_code == 201
    assert res.json()["total_price"] == 1000
    assert res.json()["status"] == "confirmed"
    assert seats(client, user) == 8
    assert len(client.get("/api/bookings/me", headers=user).json()) == 1

@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", 11])
def test_invalid_ticket_count_leaves_seats(client, admin, user, tickets):
    assert book(client, user, make_event(client, admin), tickets).status_code in (409, 422)
    assert seats(client, user) == 10

def test_cannot_book_past_event(client, admin, user):
    event = make_event(client, admin, starts_at="2000-01-01T00:00:00Z")
    assert book(client, user, event, 1).status_code == 409

def test_cancel_once_by_owner_only(client, admin, user):
    booking = book(client, user, make_event(client, admin), 3).json()["id"]
    url = f"/api/bookings/{booking}/cancel"
    assert client.post(url, headers=login(client, "other@example.com")).status_code == 403
    assert client.post(url, headers=user).json()["status"] == "cancelled"
    assert client.post(url, headers=user).status_code == 409
    assert seats(client, user) == 10

def test_cannot_cancel_after_start(client, admin, user):
    event = make_event(client, admin)
    booking = book(client, user, event, 1).json()["id"]
    past = {**EVENT, "starts_at": "2000-01-01T00:00:00Z"}
    client.put(f"/api/events/{event}", json=past, headers=admin)
    assert client.post(f"/api/bookings/{booking}/cancel", headers=user).status_code == 409
