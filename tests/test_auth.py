"""Auth tests: registration, duplicate email, login."""


def test_register_success(client):
    """Registration returns 201 and never exposes the password."""
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Иван Тестов",
            "email": "ivan@example.com",
            "password": "secret123",
            "role": "педагог",
            "org_name": "Школа №1",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "ivan@example.com"
    assert body["is_admin"] is False
    assert "password" not in body
    assert "password_hash" not in body


def test_register_duplicate_email_conflict(client):
    """Duplicate email returns 409."""
    payload = {
        "full_name": "Иван Тестов",
        "email": "dup@example.com",
        "password": "secret123",
        "role": "педагог",
        "org_name": "Школа №1",
    }
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


def test_login_invalid_credentials(client):
    """Wrong password returns 401."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "wrong"},
    )
    assert resp.status_code == 401
    