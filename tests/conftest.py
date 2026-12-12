import os

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", os.path.join(tmp_path, "test.db"))
    return TestClient(create_app())


@pytest.fixture
def make_group(client):
    def make(participants=("Dev", "Rhea", "Asha"), name="Friday dinner"):
        response = client.post("/groups", json={"name": name, "participants": list(participants)})
        assert response.status_code == 201
        return response.json()["id"]

    return make


@pytest.fixture
def add_expense(client):
    def add(group_id, **body):
        body.setdefault("description", "dinner")
        return client.post(f"/groups/{group_id}/expenses", json=body)

    return add
