"""The hosted demo fills an empty ledger with dates relative to today, so it has to work all year."""
from datetime import date

import demo_seed


def test_month_start_crosses_the_year_in_both_directions():
    assert demo_seed.month_start(date(2026, 12, 29), -1) == date(2027, 1, 1)
    assert demo_seed.month_start(date(2026, 12, 29), 0) == date(2026, 12, 1)
    assert demo_seed.month_start(date(2026, 1, 15), 1) == date(2025, 12, 1)
    for month in range(1, 13):
        demo_seed.build_transactions(date(2026, month, 28))
