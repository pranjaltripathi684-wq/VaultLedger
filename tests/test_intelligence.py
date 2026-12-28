"""The plain-English parser and recurring-payment detection."""
from datetime import date

import pytest

from intelligence import detect_recurring, parse_entry

TODAY = date(2026, 12, 15)


@pytest.mark.parametrize("text, amount, day, kind", [
    ("Lunch 250 yesterday", 250, "2026-12-14", "expense"),
    ("Uber 340 today", 340, "2026-12-15", "expense"),
    ("salary 85k on 1 oct", 85000, "2026-10-01", "income"),
])
def test_parse_entry(text, amount, day, kind):
    entry = parse_entry(text, TODAY, [])["entry"]
    assert (entry["amount"], entry["date"], entry["type"]) == (amount, day, kind)


def test_parse_entry_reports_a_missing_amount():
    assert "amount" in parse_entry("Lunch yesterday", TODAY, [])["missing"]


def rows(dates, amounts):
    return [{"id": i, "title": "Netflix", "type": "expense", "currency": "INR", "category": "Fun",
             "date": d, "amount": a, "exchange_rate": 0.012}
            for i, (d, a) in enumerate(zip(dates, amounts), 1)]


def test_monthly_payment_is_found_with_its_next_date():
    found = detect_recurring(rows(["2026-09-20", "2026-10-20", "2026-11-20"], [499] * 3), TODAY)
    assert [(f["cadence"], f["next_date"], f["amount"]) for f in found] == [("monthly", "2026-12-20", 499)]


def test_very_different_amounts_are_not_recurring():
    assert detect_recurring(rows(["2026-09-20", "2026-10-20", "2026-11-20"], [100, 900, 300]), TODAY) == []
