from fastapi.testclient import TestClient


def get_auth_token(client: TestClient, email: str = "test@example.com", password: str = "testpass123") -> str:
    client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )
    response = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    return response.json()["access_token"]


def test_search_ideas_by_title(client: TestClient):
    token = get_auth_token(client)
    client.post(
        "/ideas",
        json={"title": "Python Project", "raw_text": "Build a Python app"},
        headers={"Authorization": f"Bearer {token}"},
    )
    client.post(
        "/ideas",
        json={"title": "JavaScript App", "raw_text": "Build a JS app"},
        headers={"Authorization": f"Bearer {token}"},
    )

    response = client.get(
        "/search?q=Python",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "Python" in data[0]["title"]


def test_search_ideas_by_raw_text(client: TestClient):
    token = get_auth_token(client)
    client.post(
        "/ideas",
        json={"title": "Project A", "raw_text": "This is about machine learning"},
        headers={"Authorization": f"Bearer {token}"},
    )
    client.post(
        "/ideas",
        json={"title": "Project B", "raw_text": "This is about web development"},
        headers={"Authorization": f"Bearer {token}"},
    )

    response = client.get(
        "/search?q=machine",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "machine learning" in data[0]["raw_text"]


def test_search_case_insensitive(client: TestClient):
    token = get_auth_token(client)
    client.post(
        "/ideas",
        json={"title": "Python Project", "raw_text": "Build a Python app"},
        headers={"Authorization": f"Bearer {token}"},
    )

    response = client.get(
        "/search?q=python",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_no_results(client: TestClient):
    token = get_auth_token(client)
    client.post(
        "/ideas",
        json={"title": "Python Project", "raw_text": "Build a Python app"},
        headers={"Authorization": f"Bearer {token}"},
    )

    response = client.get(
        "/search?q=nonexistent",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json() == []


def test_search_only_returns_accessible_ideas(client: TestClient):
    token1 = get_auth_token(client, "user1@example.com")
    token2 = get_auth_token(client, "user2@example.com")

    create_response = client.post(
        "/ideas",
        json={"title": "User1 Idea", "raw_text": "Secret project"},
        headers={"Authorization": f"Bearer {token1}"},
    )
    idea_id = create_response.json()["id"]

    client.post(
        "/ideas",
        json={"title": "User2 Idea", "raw_text": "Public project"},
        headers={"Authorization": f"Bearer {token2}"},
    )

    response = client.get(
        "/search?q=project",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == idea_id


def test_search_includes_collaborated_ideas(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "Shared Idea", "raw_text": "Collaborative project"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab@example.com", "role": "viewer"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )

    collab_token = get_auth_token(client, "collab@example.com")
    response = client.get(
        "/search?q=project",
        headers={"Authorization": f"Bearer {collab_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == idea_id

