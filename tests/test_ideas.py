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


def test_create_idea(client: TestClient):
    token = get_auth_token(client)
    response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea", "status": "pending"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "My Idea"
    assert data["raw_text"] == "This is my idea"
    assert data["status"] == "pending"
    assert "id" in data
    assert "owner_id" in data


def test_create_idea_no_title(client: TestClient):
    token = get_auth_token(client)
    response = client.post(
        "/ideas",
        json={"raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] is None
    assert data["raw_text"] == "This is my idea"


def test_list_ideas(client: TestClient):
    token = get_auth_token(client)
    client.post(
        "/ideas",
        json={"title": "Idea 1", "raw_text": "First idea"},
        headers={"Authorization": f"Bearer {token}"},
    )
    client.post(
        "/ideas",
        json={"title": "Idea 2", "raw_text": "Second idea"},
        headers={"Authorization": f"Bearer {token}"},
    )
    response = client.get(
        "/ideas",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_list_ideas_empty(client: TestClient):
    token = get_auth_token(client)
    response = client.get(
        "/ideas",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json() == []


def test_get_idea(client: TestClient):
    token = get_auth_token(client)
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.get(
        f"/ideas/{idea_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == idea_id
    assert data["title"] == "My Idea"


def test_get_idea_not_found(client: TestClient):
    from uuid import uuid4
    token = get_auth_token(client)
    response = client.get(
        f"/ideas/{uuid4()}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404


def test_get_idea_unauthorized(client: TestClient):
    token1 = get_auth_token(client, "user1@example.com")
    token2 = get_auth_token(client, "user2@example.com")

    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {token1}"},
    )
    idea_id = create_response.json()["id"]

    response = client.get(
        f"/ideas/{idea_id}",
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert response.status_code == 403


def test_update_idea(client: TestClient):
    token = get_auth_token(client)
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.put(
        f"/ideas/{idea_id}",
        json={"title": "Updated Idea", "raw_text": "Updated text"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Idea"
    assert data["raw_text"] == "Updated text"


def test_update_idea_partial(client: TestClient):
    token = get_auth_token(client)
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.put(
        f"/ideas/{idea_id}",
        json={"title": "Updated Title"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["raw_text"] == "This is my idea"


def test_update_idea_unauthorized(client: TestClient):
    token1 = get_auth_token(client, "user1@example.com")
    token2 = get_auth_token(client, "user2@example.com")

    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {token1}"},
    )
    idea_id = create_response.json()["id"]

    response = client.put(
        f"/ideas/{idea_id}",
        json={"title": "Updated Idea"},
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert response.status_code == 403


def test_delete_idea(client: TestClient):
    token = get_auth_token(client)
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.delete(
        f"/ideas/{idea_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 204

    get_response = client.get(
        f"/ideas/{idea_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_response.status_code == 404


def test_delete_idea_unauthorized(client: TestClient):
    token1 = get_auth_token(client, "user1@example.com")
    token2 = get_auth_token(client, "user2@example.com")

    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {token1}"},
    )
    idea_id = create_response.json()["id"]

    response = client.delete(
        f"/ideas/{idea_id}",
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert response.status_code == 403

