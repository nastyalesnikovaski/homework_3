from decimal import Decimal

import pytest

from expense_tracker import (
    add_expense,
    delete_expense,
    load_expenses,
    parse_amount,
    parse_date,
    render_expenses,
    render_summary,
    summarize,
)


def test_add_and_load_expense(tmp_path):
    data_file = tmp_path / "expenses.json"

    expense = add_expense(
        data_file,
        Decimal("12.50"),
        "Food",
        "Lunch with friends",
        "2026-06-07",
    )
    loaded = load_expenses(data_file)

    assert expense.id == 1
    assert loaded[0].category == "food"
    assert loaded[0].amount == "12.50"


def test_summary_groups_by_category(tmp_path):
    data_file = tmp_path / "expenses.json"
    add_expense(data_file, Decimal("10.00"), "food", "Breakfast", "2026-06-07")
    add_expense(data_file, Decimal("25.00"), "books", "Novel", "2026-06-07")
    add_expense(data_file, Decimal("5.50"), "food", "Coffee", "2026-06-07")

    summary = summarize(load_expenses(data_file))

    assert summary["count"] == 3
    assert summary["total"] == Decimal("40.50")
    assert summary["by_category"]["food"] == Decimal("15.50")


def test_delete_expense(tmp_path):
    data_file = tmp_path / "expenses.json"
    add_expense(data_file, Decimal("7.00"), "transport", "Bus", "2026-06-07")

    assert delete_expense(data_file, 1) is True
    assert delete_expense(data_file, 999) is False
    assert load_expenses(data_file) == []


def test_render_outputs(tmp_path):
    data_file = tmp_path / "expenses.json"
    add_expense(data_file, Decimal("19.99"), "books", "Python book", "2026-06-07")
    expenses = load_expenses(data_file)

    assert "Python book" in render_expenses(expenses)
    assert "Total: $19.99" in render_summary(expenses)


def test_validation_helpers():
    assert parse_amount("10") == Decimal("10.00")
    assert parse_date("2026-06-07") == "2026-06-07"

    with pytest.raises(Exception):
        parse_amount("-1")

    with pytest.raises(Exception):
        parse_date("07-06-2026")
