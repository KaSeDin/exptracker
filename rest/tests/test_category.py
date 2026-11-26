import pytest
from collections.abc import Generator
from sqlalchemy.orm import Session,sessionmaker
from fastapi.testclient import TestClient
from main import app
from components.db import get_db
from sqlalchemy import create_engine,event
from models import Base


@pytest.fixture()
def session_factory(tmp_path):
    db_path = tmp_path / "test_categories.db"
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
    try:
        yield factory
    finally:
        engine.dispose()

@pytest.fixture()
def db_session(session_factory) -> Generator[Session, None, None]:
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(session_factory) -> Generator[TestClient, None, None]:
    def _get_test_db() -> Generator[Session, None, None]:
        db = session_factory()
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    app.dependency_overrides[get_db] = _get_test_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200

def test_category_lifecycle_and_status_codes(client: TestClient) -> None:
    # Create -> 201 Created
    create_resp = client.post("/api/categories/", json={"name": "Food"})
    assert create_resp.status_code == 201
    created = create_resp.json()
    category_id = created["id"]
    assert created["name"] == "Food"

    # Duplicate name -> 409 Conflict
    dup_resp = client.post("/api/categories/", json={"name": "Food"})
    assert dup_resp.status_code == 409

    # Get by ID -> 200 OK
    get_resp = client.get(f"/api/categories/{category_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Food"

    # Update -> 200 OK
    update_resp = client.put(
        f"/api/categories/{category_id}",
        json={"name": "Dining"},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Dining"

    # Delete -> 204 No Content
    delete_resp = client.delete(f"/api/categories/{category_id}")
    assert delete_resp.status_code == 204
    assert delete_resp.content == b""

    # Subsequent fetch -> 404 Not Found
    missing_resp = client.get(f"/api/categories/{category_id}")
    assert missing_resp.status_code == 404


# Will be implemented later after the part of expenses
# def test_delete_category_blocked_when_active_expense_exists(
#     client: TestClient,
#     db_session: Session,
# ) -> None:
#     cat_resp = client.post("/api/categories/", json={"name": "Utilities"})
#     assert cat_resp.status_code == 201
#     category_id = cat_resp.json()["id"]

#     expense = Expenses(
#         amount=120,
#         description="Internet bill",
#         category_id=category_id,
#         is_deleted=0,
#     )
#     db_session.add(expense)
#     db_session.commit()

#     blocked_resp = client.delete(f"/api/categories/{category_id}")
#     assert blocked_resp.status_code == 409
#     assert "Utilities" in str(blocked_resp.json())

#     # Soft-deleting the expense allows category soft-delete
#     expense.is_deleted = 1
#     db_session.commit()

#     allowed_resp = client.delete(f"/api/categories/{category_id}")
#     assert allowed_resp.status_code == 204