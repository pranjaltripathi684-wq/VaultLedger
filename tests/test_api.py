"""Creating, editing, deleting and validating transactions over HTTP."""
import pytest


def verify(client):
    return client.post("/api/audit/verify").get_json()


def test_create_saves_the_transaction(add):
    row = add(title="  Lunch  ")
    assert (row["title"], row["amount"], row["currency"]) == ("Lunch", 250, "INR")


@pytest.mark.parametrize("change", [
    {"title": ""},
    {"amount": 0},
    {"amount": -5},
    {"amount": "abc"},
    {"amount": "nan"},
    {"type": "gift"},
    {"date": "2026-02-30"},
])
def test_bad_input_is_rejected(client, conn, change):
    body = {"title": "Lunch", "amount": 250, "type": "expense", "category": "Food",
            "date": "2026-12-01", **change}
    response = client.post("/api/transactions", json=body)
    assert response.status_code == 400
    assert response.get_json()["error"]
    assert conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0


def test_edit_through_the_app_keeps_the_chain_valid(client, add):
    row = add()
    add(title="Bus")
    response = client.put(f"/api/transactions/{row['id']}", json={
        "title": "Dinner", "amount": 400, "type": "expense", "category": "Food", "date": "2026-12-01"})
    assert response.status_code == 200
    assert response.get_json()["transaction"]["title"] == "Dinner"
    assert verify(client) == {"valid": True, "compromisedId": None, "verified": 2}


def test_delete_through_the_app_keeps_the_chain_valid(client, add):
    row = add()
    add(title="Bus")
    assert client.delete(f"/api/transactions/{row['id']}").status_code == 204
    assert verify(client) == {"valid": True, "compromisedId": None, "verified": 1}


def test_unknown_transaction_returns_404(client):
    assert client.delete("/api/transactions/999999").status_code == 404


def test_sql_in_a_title_is_stored_as_text(client, add):
    title = "x'); DROP TABLE transactions;--"
    assert add(title=title)["title"] == title
    assert verify(client)["verified"] == 1
