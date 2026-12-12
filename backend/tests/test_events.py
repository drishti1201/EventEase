import pytest
from conftest import EVENT

def add(client, admin, **changes):
    return client.post("/api/events", json={**EVENT, **changes}, headers=admin)

def test_requires_token(client):
    assert client.get("/api/events").status_code in (401, 403)

def test_only_admin_can_add(client, user):
    assert add(client, user).status_code == 403

def test_duplicate_code_rejected_on_add_and_update(client, admin):
    add(client, admin)
    assert add(client, admin).status_code == 409
    second = add(client, admin, code="EV2").json()["id"]
    assert client.put(f"/api/events/{second}", json=EVENT, headers=admin).status_code == 409

def test_list_shows_only_upcoming(client, admin):
    add(client, admin)
    add(client, admin, code="OLD", starts_at="2000-01-01T00:00:00Z")
    assert [e["code"] for e in client.get("/api/events", headers=admin).json()] == ["EV1"]

@pytest.mark.parametrize("query,count", [
    ("name=rock", 1), ("venue=are", 1), ("category=sports", 0), ("min_price=501", 0),
    ("max_price=500", 1), ("date_from=2099-05-01&date_to=2099-05-01", 1)])
def test_search(client, admin, query, count):
    add(client, admin)
    assert len(client.get(f"/api/events/search?{query}", headers=admin).json()) == count

def test_delete_and_add_seats(client, admin):
    event = add(client, admin).json()["id"]
    res = client.post(f"/api/events/{event}/add-seats", json={"seats": 50}, headers=admin)
    assert res.json()["seats"] == 60
    assert client.delete(f"/api/events/{event}", headers=admin).status_code == 204
    assert client.delete(f"/api/events/{event}", headers=admin).status_code == 404
