from conftest import login

def test_register_then_login(client):
    assert login(client, "a@example.com")

def test_duplicate_email_rejected(client):
    body = {"email": "a@example.com", "password": "password123"}
    assert client.post("/api/auth/register", json=body).status_code == 201
    assert client.post("/api/auth/register", json=body).status_code == 409

def test_wrong_password_rejected(client, user):
    body = {"email": "user@example.com", "password": "wrong-password"}
    assert client.post("/api/auth/login", json=body).status_code == 401
