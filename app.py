from datetime import date, datetime
from io import StringIO
import csv
import sqlite3
from pathlib import Path

from flask import Flask, abort, flash, make_response, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "expenses.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-to-a-random-secret-key"


def get_db():
    """Open a SQLite connection and return rows as dictionaries."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                payment_method TEXT NOT NULL DEFAULT 'Cash',
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()


def valid_expense_form(form):
    title = form.get("title", "").strip()
    category = form.get("category", "").strip()
    payment_method = form.get("payment_method", "Cash").strip()
    notes = form.get("notes", "").strip()
    raw_amount = form.get("amount", "").strip()
    raw_date = form.get("expense_date", "").strip()

    if not title or len(title) > 80:
        return None, "Enter a title (maximum 80 characters)."
    if not category:
        return None, "Choose a category."
    try:
        amount = round(float(raw_amount), 2)
        if amount <= 0 or amount > 10_000_000:
            raise ValueError
    except ValueError:
        return None, "Enter a valid amount greater than 0."
    try:
        parsed_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
        if parsed_date > date.today():
            return None, "Expense date cannot be in the future."
    except ValueError:
        return None, "Choose a valid expense date."

    allowed_categories = {
        "Food", "Transport", "Shopping", "Bills", "Health",
        "Education", "Entertainment", "Travel", "Other"
    }
    allowed_methods = {"Cash", "UPI", "Debit Card", "Credit Card", "Net Banking"}
    if category not in allowed_categories:
        return None, "Choose a valid category."
    if payment_method not in allowed_methods:
        return None, "Choose a valid payment method."

    return {
        "title": title,
        "amount": amount,
        "category": category,
        "expense_date": raw_date,
        "payment_method": payment_method,
        "notes": notes[:300],
    }, None


@app.route("/")
def dashboard():
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    month_end = today.isoformat()

    with get_db() as db:
        total_all = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses"
        ).fetchone()[0]
        total_month = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE expense_date >= ? AND expense_date <= ?",
            (month_start, month_end)
        ).fetchone()[0]
        count = db.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        average = db.execute(
            "SELECT COALESCE(AVG(amount), 0) FROM expenses"
        ).fetchone()[0]
        recent = db.execute(
            "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC LIMIT 7"
        ).fetchall()
        category_rows = db.execute("""
            SELECT category, SUM(amount) AS total
            FROM expenses
            WHERE expense_date >= ? AND expense_date <= ?
            GROUP BY category ORDER BY total DESC
        """, (month_start, month_end)).fetchall()
        month_rows = db.execute("""
            SELECT strftime('%Y-%m', expense_date) AS month, SUM(amount) AS total
            FROM expenses
            WHERE expense_date >= date('now', '-5 months', 'start of month')
            GROUP BY month ORDER BY month
        """).fetchall()

    category_labels = [row["category"] for row in category_rows]
    category_values = [round(row["total"], 2) for row in category_rows]
    month_labels = [row["month"] for row in month_rows]
    month_values = [round(row["total"], 2) for row in month_rows]

    return render_template(
        "dashboard.html",
        total_all=total_all,
        total_month=total_month,
        count=count,
        average=average,
        recent=recent,
        category_labels=category_labels,
        category_values=category_values,
        month_labels=month_labels,
        month_values=month_values,
    )


@app.route("/expenses")
def expenses():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    query = "SELECT * FROM expenses WHERE 1=1"
    params = []
    if search:
        query += " AND (title LIKE ? OR notes LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    if category:
        query += " AND category = ?"
        params.append(category)
    if start_date:
        query += " AND expense_date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND expense_date <= ?"
        params.append(end_date)
    query += " ORDER BY expense_date DESC, id DESC"

    with get_db() as db:
        rows = db.execute(query, params).fetchall()
    return render_template(
        "expenses.html", expenses=rows, search=search, category=category,
        start_date=start_date, end_date=end_date
    )


@app.route("/add", methods=["GET", "POST"])
def add_expense():
    if request.method == "POST":
        data, error = valid_expense_form(request.form)
        if error:
            flash(error, "danger")
            return render_template("expense_form.html", expense=request.form, page_title="Add Expense")
        with get_db() as db:
            db.execute("""
                INSERT INTO expenses (title, amount, category, expense_date, payment_method, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (data["title"], data["amount"], data["category"], data["expense_date"],
                  data["payment_method"], data["notes"]))
            db.commit()
        flash("Expense added successfully.", "success")
        return redirect(url_for("expenses"))
    return render_template("expense_form.html", expense={"expense_date": date.today().isoformat()}, page_title="Add Expense")


@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    with get_db() as db:
        existing = db.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    if existing is None:
        abort(404)

    if request.method == "POST":
        data, error = valid_expense_form(request.form)
        if error:
            flash(error, "danger")
            return render_template("expense_form.html", expense=request.form, page_title="Edit Expense")
        with get_db() as db:
            db.execute("""
                UPDATE expenses
                SET title=?, amount=?, category=?, expense_date=?, payment_method=?, notes=?
                WHERE id=?
            """, (data["title"], data["amount"], data["category"], data["expense_date"],
                  data["payment_method"], data["notes"], expense_id))
            db.commit()
        flash("Expense updated successfully.", "success")
        return redirect(url_for("expenses"))

    return render_template("expense_form.html", expense=existing, page_title="Edit Expense")


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    with get_db() as db:
        cursor = db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        db.commit()
    if cursor.rowcount == 0:
        abort(404)
    flash("Expense deleted.", "success")
    return redirect(url_for("expenses"))


@app.route("/export")
def export_csv():
    with get_db() as db:
        rows = db.execute("""
            SELECT id, title, amount, category, expense_date, payment_method, notes
            FROM expenses ORDER BY expense_date DESC, id DESC
        """).fetchall()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Title", "Amount", "Category", "Date", "Payment Method", "Notes"])
    for row in rows:
        writer.writerow(list(row))

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=expenses_export.csv"
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    return response


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


init_db()

if __name__ == "__main__":
    app.run(debug=True)
