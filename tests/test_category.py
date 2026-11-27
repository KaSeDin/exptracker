import pytest
from uuid import uuid4


def new_uuid() -> str:
    return str(uuid4())

@pytest.fixture
def categories(client):
    response = client.get("/api/categories")
    categories=response.json()["items"]
    return categories


def test_get_all_categories(client):
    response = client.get("/api/categories")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data["items"], list)
    assert data["total"] == len(data["items"])
    

def test_get_categories_by_id(client,categories):
    for category in categories:
        response = client.get(f"/api/categories/{category['id']}")
        assert response.status_code == 200
    random = new_uuid()
    response = client.get(f"/api/categories/{random}")
    assert response.status_code == 404


def _create_category(client):
    name = f"cat-{uuid4().hex[:12]}"
    response = client.post("/api/categories", json={"name": name})
    assert response.status_code == 201
    return response.json()


def test_create_category(client):
    name = f"cat-{uuid4().hex[:12]}"
    response = client.post("/api/categories", json={"name": name})

    assert response.status_code == 201
    category = response.json()
    assert category["name"] == name
    assert category["id"]
    assert category["created_at"]

    duplicate_response = client.post("/api/categories", json={"name": name})
    assert duplicate_response.status_code == 409

    for invalid_payload in ({}, {"name": ""}, {"name": "x" * 31}):
        invalid_response = client.post("/api/categories", json=invalid_payload)
        assert invalid_response.status_code == 422


def test_delete_category(client):
    category = _create_category(client)

    response = client.delete(f"/api/categories/{category['id']}")
    assert response.status_code == 204
    assert response.content == b""

    assert client.get(f"/api/categories/{category['id']}").status_code == 404
    assert client.delete(f"/api/categories/{category['id']}").status_code == 404
    assert client.delete(f"/api/categories/{new_uuid()}").status_code == 404


def test_update_category(client):
    category = _create_category(client)
    other_category = _create_category(client)
    updated_name = f"cat-{uuid4().hex[:12]}"

    response = client.put(
        f"/api/categories/{category['id']}",
        json={"name": updated_name},
    )
    assert response.status_code == 200
    updated_category = response.json()
    assert updated_category["id"] == category["id"]
    assert updated_category["name"] == updated_name

    duplicate_response = client.put(
        f"/api/categories/{category['id']}",
        json={"name": other_category["name"]},
    )
    assert duplicate_response.status_code == 409

    assert client.put(
        f"/api/categories/{new_uuid()}",
        json={"name": updated_name},
    ).status_code == 404

    for invalid_payload in ({}, {"name": ""}, {"name": "x" * 31}):
        invalid_response = client.put(
            f"/api/categories/{category['id']}",
            json=invalid_payload,
        )
        assert invalid_response.status_code == 422

