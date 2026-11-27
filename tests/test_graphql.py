from uuid import uuid4


def _graphql(client, query: str, variables: dict | None = None) -> dict:
    response = client.post(
        "/graphql",
        json={"query": query, "variables": variables or {}},
    )
    assert response.status_code == 200
    result = response.json()
    assert "errors" not in result, result.get("errors")
    return result["data"]


def _create_category(client) -> dict:
    response = client.post(
        "/api/categories",
        json={"name": f"gql-{uuid4().hex[:12]}"},
    )
    assert response.status_code == 201
    return response.json()


def _create_expense(
    client,
    category_id: str,
    amount: int,
    spent_on: str = "2098-07-15T12:00:00+00:00",
) -> dict:
    response = client.post(
        "/api/expenses",
        json={
            "amount": amount,
            "description": f"graphql expense {uuid4().hex[:8]}",
            "category_id": category_id,
            "spent_on": spent_on,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_graphql_expenses_query(client):
    category = _create_category(client)
    first_expense = _create_expense(client, category["id"], 100)
    second_expense = _create_expense(
        client,
        category["id"],
        200,
        "2098-07-20T12:00:00+00:00",
    )
    _create_expense(
        client,
        category["id"],
        400,
        "2098-08-01T00:00:00+00:00",
    )

    data = _graphql(
        client,
        """
        query Expenses($categoryId: String!, $fromDate: String, $toDate: String) {
          expenses(categoryId: $categoryId, fromDate: $fromDate, toDate: $toDate) {
            total
            expenses {
              id
              amount
              description
              spentOn
              category { id name }
            }
          }
        }
        """,
        {
            "categoryId": category["id"],
            "fromDate": "2098-07-01",
            "toDate": "2098-08-01",
        },
    )

    result = data["expenses"]
    assert result["total"] == 300
    assert {item["id"] for item in result["expenses"]} == {
        first_expense["id"],
        second_expense["id"],
    }
    assert all(item["category"]["id"] == category["id"] for item in result["expenses"])


def test_graphql_categories_query(client):
    category = _create_category(client)
    _create_expense(client, category["id"], 125)
    _create_expense(client, category["id"], 75)
    _create_category(client)

    data = _graphql(
        client,
        """
        query Categories($categoryId: String) {
          categories(categoryId: $categoryId) {
            id
            name
            total
            expenses { id amount description spentOn }
          }
        }
        """,
        {"categoryId": category["id"]},
    )

    assert len(data["categories"]) == 1
    result = data["categories"][0]
    assert result["id"] == category["id"]
    assert result["name"] == category["name"]
    assert result["total"] == 200
    assert sorted(item["amount"] for item in result["expenses"]) == [75, 125]
    assert all(item["id"] and item["description"] for item in result["expenses"])


def test_graphql_add_expense_mutation(client):
    category = _create_category(client)
    payload = {
        "amount": 875,
        "description": f"graphql add {uuid4().hex[:8]}",
        "categoryId": category["id"],
        "spentOn": "2098-07-15T12:00:00+00:00",
    }

    data = _graphql(
        client,
        """
        mutation AddExpense($data: ExpenseInput!) {
          addExpense(data: $data) {
            id
            amount
            description
            spentOn
            createdAt
            category { id name }
          }
        }
        """,
        {"data": payload},
    )

    created_expense = data["addExpense"]
    assert created_expense["amount"] == payload["amount"]
    assert created_expense["description"] == payload["description"]
    assert created_expense["spentOn"] == payload["spentOn"]
    assert created_expense["createdAt"]
    assert created_expense["category"]["id"] == category["id"]

    rest_response = client.get(f"/api/expenses/{created_expense['id']}")
    assert rest_response.status_code == 200


def test_graphql_delete_expense_mutation(client):
    category = _create_category(client)
    expense = _create_expense(client, category["id"], 250)

    data = _graphql(
        client,
        """
        mutation DeleteExpense($expenseId: String!) {
          deleteExpense(expenseId: $expenseId)
        }
        """,
        {"expenseId": expense["id"]},
    )

    assert data["deleteExpense"] is True
    assert client.get(f"/api/expenses/{expense['id']}").status_code == 404
