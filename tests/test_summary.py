from uuid import uuid4


def _create_category(client) -> dict:
    response = client.post(
        "/api/categories",
        json={"name": f"sum-{uuid4().hex[:12]}"},
    )
    assert response.status_code == 201
    return response.json()


def _create_expense(client, category_id: str, amount: int, spent_on: str) -> dict:
    response = client.post(
        "/api/expenses",
        json={
            "amount": amount,
            "description": f"summary expense {uuid4().hex[:8]}",
            "category_id": category_id,
            "spent_on": spent_on,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_summary_requires_month(client):
    for params in ({}, {"month": "2098"}):
        response = client.get("/api/summary", params=params)
        assert response.status_code == 400


def test_summary_with_no_expenses(client):
    response = client.get("/api/summary", params={"month": "2099-12"})

    assert response.status_code == 200
    assert response.json() == {
        "month": 12,
        "year": 2099,
        "total": 0,
        "categories": [],
    }


def test_summary_groups_expenses_by_category_and_month(client):
    first_category = _create_category(client)
    second_category = _create_category(client)

    _create_expense(
        client,
        first_category["id"],
        100,
        "2098-07-10T12:00:00+00:00",
    )
    _create_expense(
        client,
        first_category["id"],
        200,
        "2098-07-20T12:00:00+00:00",
    )
    _create_expense(
        client,
        second_category["id"],
        50,
        "2098-07-25T12:00:00+00:00",
    )
    _create_expense(
        client,
        first_category["id"],
        400,
        "2098-08-01T00:00:00+00:00",
    )

    response = client.get("/api/summary", params={"month": "2098-07"})

    assert response.status_code == 200
    summary = response.json()
    assert summary["month"] == 7
    assert summary["year"] == 2098

    categories = {item["id"]: item for item in summary["categories"]}
    assert categories[first_category["id"]]["group_total"] == 300
    assert categories[second_category["id"]]["group_total"] == 50
    assert summary["total"] == sum(
        item["group_total"] for item in summary["categories"]
    )
    for category in summary["categories"]:
        assert category["share_percentage"] == round(
            category["group_total"] / summary["total"] * 100,
            2,
        )
