"""The hash chain: what it catches, and what it doesn't."""
from app import GENESIS_HASH, compute_row_hash, rebuild_ledger_chain, verify_ledger_integrity


def test_hash_is_repeatable_and_depends_on_the_previous_hash():
    row = ("2026-12-01", "Lunch", 250, "expense", "Food")
    assert compute_row_hash(GENESIS_HASH, *row) == compute_row_hash(GENESIS_HASH, *row)
    assert compute_row_hash(GENESIS_HASH, *row) != compute_row_hash("1" * 64, *row)


def test_each_row_links_to_the_one_before(conn, add):
    first, second = add(title="Lunch"), add(title="Bus")
    assert first["prev_hash"] == GENESIS_HASH
    assert second["prev_hash"] == first["curr_hash"]
    assert verify_ledger_integrity(conn) == (True, None, 2)


def test_editing_the_database_directly_is_detected(conn, add):
    add(title="Lunch")
    target = add(title="Rent", amount=9000)
    add(title="Bus")
    conn.execute("UPDATE transactions SET amount = 90 WHERE id = ?", (target["id"],))
    conn.commit()
    assert verify_ledger_integrity(conn) == (False, target["id"], 3)


def test_deleting_a_row_directly_is_detected(conn, add):
    first = add(title="Lunch")
    second = add(title="Bus")
    conn.execute("DELETE FROM transactions WHERE id = ?", (first["id"],))
    conn.commit()
    assert verify_ledger_integrity(conn) == (False, second["id"], 1)


def test_known_limit_recomputing_the_chain_hides_an_edit(conn, add):
    """The hash has no secret key, so someone who re-hashes every row is not caught."""
    row = add(title="Rent", amount=9000)
    conn.execute("UPDATE transactions SET amount = 90 WHERE id = ?", (row["id"],))
    rebuild_ledger_chain(conn)
    assert verify_ledger_integrity(conn)[0] is True
