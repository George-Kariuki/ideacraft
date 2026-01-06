from fastapi.testclient import TestClient


def test_register(client: TestClient):
    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert "user_id" in data


def test_register_duplicate_email(client: TestClient):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_login(client: TestClient):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    response = client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert "user_id" in data


def test_login_wrong_password(client: TestClient):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    response = client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "wrongpass"},
    )
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]


def test_login_nonexistent_user(client: TestClient):
    response = client.post(
        "/auth/login",
        json={"email": "nonexistent@example.com", "password": "testpass123"},
    )
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]


def test_me(client: TestClient):
    register_response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    token = register_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert "created_at" in data


def test_me_invalid_token(client: TestClient):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid_token"},
    )
    assert response.status_code == 401


def test_me_no_token(client: TestClient):
    response = client.get("/auth/me")
    assert response.status_code == 403


def test_refresh_token(client: TestClient):
    register_response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    refresh_token = register_response.json()["refresh_token"]

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["access_token"] != register_response.json()["access_token"]
    assert data["refresh_token"] != refresh_token


def test_refresh_token_invalid(client: TestClient):
    response = client.post(
        "/auth/refresh",
        json={"refresh_token": "invalid_token"},
    )
    assert response.status_code == 401
    assert "Invalid refresh token" in response.json()["detail"]


def test_logout(client: TestClient):
    register_response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    refresh_token = register_response.json()["refresh_token"]

    response = client.post(
        "/auth/logout",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 204

    refresh_response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_response.status_code == 401
    assert "not found or revoked" in refresh_response.json()["detail"]


def test_refresh_after_logout(client: TestClient):
    register_response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    refresh_token = register_response.json()["refresh_token"]

    client.post(
        "/auth/logout",
        json={"refresh_token": refresh_token},
    )

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 401

