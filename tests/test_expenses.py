from uuid import uuid4

import pytest


def new_uuid() -> str:
    return str(uuid4())


def _create_category(client) -> dict:
    response = client.post(
        "/api/categories",
        json={"name": f"cat-{uuid4().hex[:12]}"},
    )
    assert response.status_code == 201
    return response.json()


def _create_expense(client) -> dict:
    category = _create_category(client)
    response = client.post(
        "/api/expenses",
        json={
            "amount": 1200,
            "description": f"test expense {uuid4().hex[:8]}",
            "category_id": category["id"],
            "spent_on": "2026-11-27T12:00:00+00:00",
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def expense(client):
    return _create_expense(client)


def test_get_all_expenses(client, expense):
    category_id = expense["category"]["id"]
    response = client.get("/api/expenses", params={"category_id": category_id})

    assert response.status_code == 200
    data = response.json()
    assert any(item["id"] == expense["id"] for item in data["expenses"])
    assert data["total"] == expense["amount"]


def test_get_expense_by_id(client, expense):
    response = client.get(f"/api/expenses/{expense['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == expense["id"]
    assert client.get(f"/api/expenses/{new_uuid()}").status_code == 404


def test_create_expense(client):
    category = _create_category(client)
    payload = {
        "amount": 2500,
        "description": f"created expense {uuid4().hex[:8]}",
        "category_id": category["id"],
        "spent_on": "2026-11-27T12:00:00+00:00",
    }

    response = client.post("/api/expenses", json=payload)

    assert response.status_code == 201
    created_expense = response.json()
    assert created_expense["amount"] == payload["amount"]
    assert created_expense["description"] == payload["description"]
    assert created_expense["category"]["id"] == category["id"]
    assert created_expense["id"]
    assert created_expense["created_at"]

    for invalid_payload in (
        {},
        {**payload, "amount": -1},
        {**payload, "description": ""},
        {**payload, "description": "x" * 101},
    ):
        assert client.post("/api/expenses", json=invalid_payload).status_code == 422

    assert client.post(
        "/api/expenses",
        json={**payload, "category_id": new_uuid()},
    ).status_code == 404


def test_update_expense(client, expense):
    new_category = _create_category(client)
    updated_description = f"updated expense {uuid4().hex[:8]}"
    response = client.put(
        f"/api/expenses/{expense['id']}",
        json={
            "amount": 3500,
            "description": updated_description,
            "category_id": new_category["id"],
        },
    )

    assert response.status_code == 200
    updated_expense = response.json()
    assert updated_expense["id"] == expense["id"]
    assert updated_expense["amount"] == 3500
    assert updated_expense["description"] == updated_description
    assert updated_expense["category"]["id"] == new_category["id"]

    assert client.put(
        f"/api/expenses/{new_uuid()}",
        json={"amount": 100},
    ).status_code == 404
    assert client.put(
        f"/api/expenses/{expense['id']}",
        json={"category_id": new_uuid()},
    ).status_code == 404

    for invalid_payload in (
        {"amount": 0},
        {"description": ""},
        {"description": "x" * 101},
    ):
        assert client.put(
            f"/api/expenses/{expense['id']}",
            json=invalid_payload,
        ).status_code == 422


def test_delete_expense(client, expense):
    response = client.delete(f"/api/expenses/{expense['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/api/expenses/{expense['id']}").status_code == 404
    assert client.delete(f"/api/expenses/{expense['id']}").status_code == 404
    assert client.delete(f"/api/expenses/{new_uuid()}").status_code == 404
