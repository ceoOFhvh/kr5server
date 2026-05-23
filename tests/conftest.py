import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage
from app.websocket import manager


@pytest.fixture(autouse=True)
def clean_state():
    storage.reset()
    manager.reset()
    yield
    storage.reset()
    manager.reset()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def user_headers():
    return {"X-User-Id": "10", "X-User-Role": "user"}


@pytest.fixture
def admin_headers():
    return {"X-User-Id": "1", "X-User-Role": "admin"}
