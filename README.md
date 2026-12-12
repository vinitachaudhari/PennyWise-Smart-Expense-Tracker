# PennyWise – Smart Expense Tracker

A responsive expense-tracking web application built with **Python, Flask, SQLite, Bootstrap and Chart.js**. It helps users record daily expenses, review spending patterns and export transaction data.

## Features

- Dashboard with total spending, current-month spending, transaction count and average expense.
- Add, view, edit and delete expenses (CRUD).
- Categorize expenses and record payment methods.
- Search expenses and filter by category or date range.
- Monthly spending bar chart and category doughnut chart.
- Export all expenses to CSV.
- SQLite database is created automatically on first run.
- Form validation and parameterized SQL queries.

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Flask | Web framework and routing |
| SQLite | Persistent database |
| HTML, CSS, Bootstrap | Responsive user interface |
| Chart.js | Dashboard charts |

## Project structure

```text
smart_expense_tracker/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── expenses.db          # created automatically; not committed to GitHub
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── expenses.html
│   ├── expense_form.html
│   └── 404.html
└── static/
    └── css/
        └── style.css
```

## Run locally

**1. Install Python 3.10 or later.**

**2. Open a terminal in this project folder.**

**3. Create and activate a virtual environment (Windows PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

**4. Install dependencies:**

```bash
pip install -r requirements.txt
```

**5. Start the application:**

```bash
python app.py
```

**6. Open this address in your browser:**

```text
http://127.0.0.1:5000
```

The SQLite database file is created automatically in the project folder.

## How to use

1. Select **Add Expense** and enter the title, amount, category, date and payment method.
2. Open **All Expenses** to search, filter, edit or delete transactions.
3. Return to **Dashboard** to review charts and summary metrics.
4. Select **Export CSV** to download the recorded transactions.

## Database design

The `expenses` table stores:

- `id` – unique transaction ID
- `title` – expense name
- `amount` – amount in INR
- `category` – spending category
- `expense_date` – transaction date
- `payment_method` – cash, UPI, card or net banking
- `notes` – optional description
- `created_at` – record creation timestamp

## Future improvements

- User registration and login.
- Monthly budgets and budget alerts.
- Recurring expense reminders.
- Income tracking and savings goals.
- Deploy the app to a cloud hosting platform.
- Add automated tests and pagination.

## Resume description

**PennyWise – Smart Expense Tracker | Python, Flask, SQLite, Bootstrap**

Developed a responsive expense management web application with CRUD operations, category-wise and date-wise filtering, monthly spending visualizations, and CSV export. Used Flask for backend routing and SQLite for persistent data storage.

## Notes

- This is a portfolio/demo project. It does not connect to bank accounts or process payments.
- Chart.js and Bootstrap are loaded from CDNs, so an internet connection is needed for their styling and charts.
- Before deploying publicly, replace the development secret key, add CSRF protection and authentication, and disable Flask debug mode.
