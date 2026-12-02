from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_create_prompt():
    payload = {
        "name": "Test Assistant",
        "description": "A test prompt",
        "content": "You are a helpful assistant.",
        "variables": ["user_name"]
    }

    response = client.post("/prompts", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Test Assistant"
    assert data["status"] == "Draft"
    assert data["current_version"] == 1

    assert data["id"] is not None
    assert data["initial_version"]["id"] is not None
    assert data["initial_version"]["version_number"] == 1