"""Point the app at a throwaway database before it is imported."""
import os
import sys
import tempfile
from pathlib import Path

import pytest

_TMP = tempfile.mkdtemp(prefix="vaultledger-tests-")
os.environ["VAULTLEDGER_DB"] = os.path.join(_TMP, "test.db")
os.environ.pop("VAULTLEDGER_DEMO", None)
os.environ.pop("VERCEL", None)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app as vault  # noqa: E402
from db import get_db_connection  # noqa: E402


@pytest.fixture
def conn():
    connection = get_db_connection()
    connection.execute("DELETE FROM transactions")
    connection.commit()
    yield connection
    connection.close()


@pytest.fixture
def client(conn):
    return vault.app.test_client()


@pytest.fixture
def add(client):
    """Create a transaction through the API and return the saved row."""
    def _add(**overrides):
        body = {"title": "Lunch", "amount": 250, "type": "expense", "category": "Food",
                "date": "2026-12-01", "currency": "INR", **overrides}
        response = client.post("/api/transactions", json=body)
        assert response.status_code == 201, response.get_json()
        return response.get_json()["transaction"]
    return _add
