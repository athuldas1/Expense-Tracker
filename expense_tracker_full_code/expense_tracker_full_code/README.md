# SmartExpense - Expense Tracker

A Django-based expense tracker with income, expenses, categories, reports, password visibility toggle, category icons, and category suggestions.

## Requirements
- Python 3.10+

## Setup

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open:
- http://127.0.0.1:8000/

## Features included
- Register / login with security question verification
- Show / hide password toggle
- Income management
- Expense management
- Category and subcategory management
- Category edit option
- Category and subcategory icons
- Category suggestions while typing custom category
- Income source suggestions while typing
- PDF report download

## Notes
- If you already extracted an older broken version, delete that folder first and extract this package fresh.
- The database file `db.sqlite3` is included for convenience.
