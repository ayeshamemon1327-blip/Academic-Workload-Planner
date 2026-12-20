
from datetime import date, timedelta
from priority import calculate_priority


def test_priority_for_due_today():
    result = calculate_priority(
        date.today(),
        5,
        3
    )

    assert result == 86.0


def test_priority_for_distant_deadline():
    future_date = date.today() + timedelta(days=30)

    result = calculate_priority(
        future_date,
        5,
        3
    )

    assert result == 51.0


def test_priority_increases_with_importance():
    due_date = date.today() + timedelta(days=5)

    low_importance = calculate_priority(due_date, 1, 3)
    high_importance = calculate_priority(due_date, 5, 3)

    assert high_importance > low_importance


def test_priority_is_between_zero_and_100():
    result = calculate_priority(
        date.today(),
        3,
        5
    )

    assert 0 <= result <= 100
