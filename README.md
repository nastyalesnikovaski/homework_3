# Homework 3: Expense Tracker

A small Python command-line app for tracking personal expenses. It stores data in a local JSON file, so it works without a database or internet connection.

## Features

- Add expenses with amount, category, description, and date
- List all expenses in a readable table
- Show total spending and totals by category
- Delete an expense by ID
- Use a custom data file for tests or separate budgets

## Requirements

- Python 3.11+

## Quick Start

```bash
python expense_tracker.py add 12.50 food "Lunch"
python expense_tracker.py add 45 transport "Taxi to airport" --date 2026-06-07
python expense_tracker.py list
python expense_tracker.py summary
python expense_tracker.py delete 1
```

By default, the app stores data in `expenses.json`.

## Commands

### Add an expense

```bash
python expense_tracker.py add 19.99 books "Python book"
```

### List expenses

```bash
python expense_tracker.py list
```

### Show summary

```bash
python expense_tracker.py summary
```

### Delete expense

```bash
python expense_tracker.py delete 2
```

### Use another data file

```bash
python expense_tracker.py --file my_budget.json add 100 education "Online course"
```

## Run Tests

```bash
python -m pip install -e ".[dev]"
python -m pytest
```
