from fastapi.testclient import TestClient




def test_create_prompt(test_app):
    
    client = TestClient(test_app)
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


def test_create_prompt_missing_content(test_app):

    client = TestClient(test_app)
    payload = {
        "name": "Invalid Assistant",
        "description": "Missing content",
        "variables": ["user_name"]
    }

    response = client.post("/prompts", json=payload)

    assert response.status_code == 422

    errors = response.json()["detail"]
    assert any(error["loc"][-1] == "content" for error in errors)