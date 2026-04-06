import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.main as main_module
from app.core.auth import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.record import Record
from app.models.user import User


@pytest.fixture
def test_env(tmp_path, monkeypatch):
    database_url = f"sqlite:///{tmp_path / 'test.db'}"
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(main_module, "engine", engine)

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield {
            "client": client,
            "session_factory": testing_session_local,
        }

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def client(test_env):
    return test_env["client"]


@pytest.fixture
def session_factory(test_env):
    return test_env["session_factory"]


@pytest.fixture
def seeded_users(session_factory):
    users = {
        "admin": {
            "name": "Admin User",
            "email": "admin@example.com",
            "password": "adminpass",
            "role": "admin",
            "is_active": True,
        },
        "analyst": {
            "name": "Analyst User",
            "email": "analyst@example.com",
            "password": "analystpass",
            "role": "analyst",
            "is_active": True,
        },
        "viewer": {
            "name": "Viewer User",
            "email": "viewer@example.com",
            "password": "viewerpass",
            "role": "viewer",
            "is_active": True,
        },
        "inactive": {
            "name": "Inactive User",
            "email": "inactive@example.com",
            "password": "inactivepass",
            "role": "viewer",
            "is_active": False,
        },
    }

    seeded = {}
    with session_factory() as db:
        for key, data in users.items():
            user = User(
                name=data["name"],
                email=data["email"],
                password=hash_password(data["password"]),
                role=data["role"],
                is_active=data["is_active"],
            )
            db.add(user)
            db.flush()
            seeded[key] = {
                "id": user.id,
                "name": data["name"],
                "email": data["email"],
                "password": data["password"],
                "role": data["role"],
                "is_active": data["is_active"],
            }
        db.commit()

    return seeded


@pytest.fixture
def auth_headers(client):
    def _headers(email: str, password: str):
        response = client.post(
            "/auth/login",
            json={"email": email, "password": password},
        )
        assert response.status_code == 200, response.text
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _headers


@pytest.fixture
def seed_records(session_factory):
    def _seed(records: list[dict]):
        created = []
        with session_factory() as db:
            for record_data in records:
                record = Record(
                    user_id=record_data["user_id"],
                    amount=record_data["amount"],
                    type=record_data["type"],
                    category=record_data["category"],
                    date=record_data["date"],
                    notes=record_data.get("notes"),
                )
                db.add(record)
                db.flush()
                created.append(
                    {
                        "id": record.id,
                        "user_id": record.user_id,
                        "amount": record.amount,
                        "type": record.type,
                        "category": record.category,
                        "date": record.date,
                        "notes": record.notes,
                    }
                )
            db.commit()
        return created

    return _seed
