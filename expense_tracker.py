from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


DEFAULT_DATA_FILE = Path("expenses.json")


@dataclass(frozen=True)
class Expense:
    id: int
    amount: str
    category: str
    description: str
    date: str

    @property
    def amount_decimal(self) -> Decimal:
        return Decimal(self.amount)


def load_expenses(path: Path) -> list[Expense]:
    if not path.exists():
        return []

    try:
        raw_expenses = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Data file is not valid JSON: {path}") from exc

    return [Expense(**item) for item in raw_expenses]


def save_expenses(path: Path, expenses: list[Expense]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(expense) for expense in expenses]
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def parse_amount(value: str) -> Decimal:
    try:
        amount = Decimal(value).quantize(Decimal("0.01"))
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("amount must be a valid number") from exc

    if amount <= 0:
        raise argparse.ArgumentTypeError("amount must be greater than zero")
    return amount


def parse_date(value: str) -> str:
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise argparse.ArgumentTypeError("date must use YYYY-MM-DD format") from exc
    return value


def next_expense_id(expenses: list[Expense]) -> int:
    if not expenses:
        return 1
    return max(expense.id for expense in expenses) + 1


def add_expense(
    path: Path,
    amount: Decimal,
    category: str,
    description: str,
    expense_date: str,
) -> Expense:
    expenses = load_expenses(path)
    expense = Expense(
        id=next_expense_id(expenses),
        amount=str(amount),
        category=category.strip().lower(),
        description=description.strip(),
        date=expense_date,
    )
    expenses.append(expense)
    save_expenses(path, expenses)
    return expense


def delete_expense(path: Path, expense_id: int) -> bool:
    expenses = load_expenses(path)
    filtered = [expense for expense in expenses if expense.id != expense_id]

    if len(filtered) == len(expenses):
        return False

    save_expenses(path, filtered)
    return True


def summarize(expenses: list[Expense]) -> dict[str, Any]:
    total = sum((expense.amount_decimal for expense in expenses), Decimal("0.00"))
    by_category: dict[str, Decimal] = {}

    for expense in expenses:
        by_category[expense.category] = (
            by_category.get(expense.category, Decimal("0.00")) + expense.amount_decimal
        )

    return {
        "count": len(expenses),
        "total": total,
        "by_category": dict(sorted(by_category.items())),
    }


def format_money(value: Decimal) -> str:
    return f"${value.quantize(Decimal('0.01'))}"


def render_expenses(expenses: list[Expense]) -> str:
    if not expenses:
        return "No expenses yet."

    lines = ["ID  Date        Category       Amount    Description"]
    lines.append("--  ----------  -------------  --------  -----------")

    for expense in expenses:
        lines.append(
            f"{expense.id:<2}  {expense.date:<10}  "
            f"{expense.category:<13}  "
            f"{format_money(expense.amount_decimal):>8}  "
            f"{expense.description}"
        )

    return "\n".join(lines)


def render_summary(expenses: list[Expense]) -> str:
    summary = summarize(expenses)
    if summary["count"] == 0:
        return "No expenses yet."

    lines = [
        f"Expenses: {summary['count']}",
        f"Total: {format_money(summary['total'])}",
        "",
        "By category:",
    ]

    for category, amount in summary["by_category"].items():
        lines.append(f"- {category}: {format_money(amount)}")

    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Track personal expenses in a local JSON file."
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help="Path to the JSON data file.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new expense.")
    add_parser.add_argument("amount", type=parse_amount)
    add_parser.add_argument("category")
    add_parser.add_argument("description")
    add_parser.add_argument("--date", type=parse_date, default=date.today().isoformat())

    subparsers.add_parser("list", help="List saved expenses.")

    delete_parser = subparsers.add_parser("delete", help="Delete an expense by ID.")
    delete_parser.add_argument("id", type=int)

    subparsers.add_parser("summary", help="Show spending summary.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        expense = add_expense(
            args.file,
            args.amount,
            args.category,
            args.description,
            args.date,
        )
        print(f"Added expense #{expense.id}: {format_money(expense.amount_decimal)}")
        return

    if args.command == "list":
        print(render_expenses(load_expenses(args.file)))
        return

    if args.command == "delete":
        if delete_expense(args.file, args.id):
            print(f"Deleted expense #{args.id}.")
        else:
            print(f"Expense #{args.id} was not found.")
        return

    if args.command == "summary":
        print(render_summary(load_expenses(args.file)))


if __name__ == "__main__":
    main()
