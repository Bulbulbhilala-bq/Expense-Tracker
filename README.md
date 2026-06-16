# SpendWise — Expense Tracker

A full-stack expense tracker built with Python Flask + HTML/CSS.

## Setup

```bash
cd expense_tracker
pip install -r requirements.txt
python app.py
```

Then open: http://localhost:5000

## Demo Credentials
- **Username:** demo
- **Password:** demo123

## Features
- **Login page** with demo credentials
- **Add Expense** — title, amount, category (7 options), date, optional note
- **Expenses List** — summary stats, search & filter, edit and delete with modal confirm
- Expenses persist to `expenses.json` between restarts
- Category badges with color coding
- Responsive dark-themed UI

## Project Structure
```
expense_tracker/
├── app.py              ← Flask backend
├── requirements.txt
├── expenses.json       ← Auto-created on first add
└── templates/
    ├── base.html       ← Shared layout + nav
    ├── login.html      ← Login page
    ├── add_expense.html← Add / Edit form
    └── expenses.html   ← Expenses list + stats
```
