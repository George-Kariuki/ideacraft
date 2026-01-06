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


def test_invite_collaborator(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab@example.com", "role": "viewer"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["collaborator_email"] == "collab@example.com"
    assert data["role"] == "viewer"
    assert data["idea_id"] == idea_id


def test_invite_collaborator_editor(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab@example.com", "role": "editor"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert response.status_code == 201
    assert response.json()["role"] == "editor"


def test_invite_collaborator_invalid_role(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab@example.com", "role": "invalid"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert response.status_code == 400


def test_invite_collaborator_not_owner(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    other_token = get_auth_token(client, "other@example.com")

    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab@example.com", "role": "viewer"},
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert response.status_code == 403


def test_invite_duplicate_collaborator(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab@example.com", "role": "viewer"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    response = client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab@example.com", "role": "editor"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert response.status_code == 400


def test_list_collaborators(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab1@example.com", "role": "viewer"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "collab2@example.com", "role": "editor"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )

    response = client.get(
        f"/ideas/{idea_id}/collaborators",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_list_collaborators_as_collaborator(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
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
        f"/ideas/{idea_id}/collaborators",
        headers={"Authorization": f"Bearer {collab_token}"},
    )
    assert response.status_code == 200


def test_list_collaborators_unauthorized(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    other_token = get_auth_token(client, "other@example.com")

    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    response = client.get(
        f"/ideas/{idea_id}/collaborators",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert response.status_code == 403


def test_collaborator_can_access_idea(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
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
        f"/ideas/{idea_id}",
        headers={"Authorization": f"Bearer {collab_token}"},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "My Idea"


def test_editor_collaborator_can_update_idea(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "editor@example.com", "role": "editor"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )

    editor_token = get_auth_token(client, "editor@example.com")
    response = client.put(
        f"/ideas/{idea_id}",
        json={"title": "Updated by Editor"},
        headers={"Authorization": f"Bearer {editor_token}"},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated by Editor"


def test_viewer_collaborator_cannot_update_idea(client: TestClient):
    owner_token = get_auth_token(client, "owner@example.com")
    create_response = client.post(
        "/ideas",
        json={"title": "My Idea", "raw_text": "This is my idea"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    idea_id = create_response.json()["id"]

    client.post(
        f"/ideas/{idea_id}/collaborators",
        json={"collaborator_email": "viewer@example.com", "role": "viewer"},
        headers={"Authorization": f"Bearer {owner_token}"},
    )

    viewer_token = get_auth_token(client, "viewer@example.com")
    response = client.put(
        f"/ideas/{idea_id}",
        json={"title": "Updated by Viewer"},
        headers={"Authorization": f"Bearer {viewer_token}"},
    )
    assert response.status_code == 403

