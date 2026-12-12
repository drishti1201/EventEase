import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.db import make_admin

def login(client, email):
    body = {"email": email, "password": "password123"}
    client.post("/api/auth/register", json=body)
    token = client.post("/api/auth/login", json=body).json()["token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "test.db"))
    with TestClient(app) as c:
        yield c

@pytest.fixture
def user(client):
    return login(client, "user@example.com")

@pytest.fixture
def admin(client):
    headers = login(client, "admin@example.com")
    make_admin(client.app.state.db_path, "admin@example.com")
    return headers

EVENT = {"code": "EV1", "name": "Rock Night", "venue": "Arena", "category": "concert",
         "starts_at": "2099-05-01T18:00:00Z", "price": 500, "seats": 10}
